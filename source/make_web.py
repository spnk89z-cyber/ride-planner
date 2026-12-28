"""Deterministically build the web/OTA files from the canonical source."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"

def outputs(build: int):
    template = (SOURCE / "app.src.html").read_text(encoding="utf-8")
    assert template.count("/*CITIES*/") == 1 and template.count("__BUILD__") == 1
    html = template.replace("/*CITIES*/", (SOURCE / "cities.js").read_text(encoding="utf-8")).replace("__BUILD__", str(build))
    return html.encode("utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail if generated outputs or manifest are stale")
    args = parser.parse_args()
    path = ROOT / "config.json"
    config = json.loads(path.read_text())
    build = config["build"]
    if not isinstance(build, int) or build < 1:
        raise ValueError("Config build must be a positive integer")
    html = outputs(build)
    digest = hashlib.sha256(html).hexdigest()
    if args.check:
        for name in ("app.html", "index.html"):
            if (ROOT / name).read_bytes() != html:
                raise SystemExit(f"{name} is stale. Run python source/make_web.py.")
        if config.get("sha256") != digest:
            raise SystemExit("config.json checksum is stale")
    else:
        for name in ("app.html", "index.html"):
            (ROOT / name).write_bytes(html)
        config["sha256"] = digest
        path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    print(f"Web build {build}: SHA-256 {digest}")

if __name__ == "__main__":
    main()
