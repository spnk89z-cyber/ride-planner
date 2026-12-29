"""Build the map's charging-station tiles from the open India EV Charging dataset.

Usage: python source/make_stations.py path/to/charging_stations.csv --date 2026-12-01
Dataset: https://github.com/reclaimchennai/india-ev-charging-dataset (ODbL 1.0)

Output: stations/<lat>_<lng>.json, one file per 1-degree square, and stations/index.json.
Row: [lat, lng, name, operator index, plug bits, kW, price, number of sources]
"""
import argparse
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "stations"
CCS2, TYPE2, SOCKET, ATHER, OLA, OTHER = 1, 2, 4, 8, 16, 32  # 0 = plug type not published
PLUGS = {"CCS2": CCS2, "Type2": TYPE2, "3-pin/15A": SOCKET}
UNKNOWN = {"unknown", "others", ""}

def text(value, limit):
    return re.sub(r"\s+", " ", value or "").strip()[:limit]

def is_public(access):
    # Some rows hold the words split into single characters ("P|u|b|l|i|c").
    # Code 20 is used for apartment, office and campus chargers.
    if access.strip() == "20":
        return False
    return "private" not in access.replace("|", "").lower()

def plugs(row):
    """Return (plug bits, kW of the fastest plug the app can plan with)."""
    bits, power = 0, defaultdict(float)
    for part in row["connectors"].split(";"):
        kind, _, detail = part.strip().partition("@")
        kind = re.sub(r"x\d+$", "", kind).strip()
        if kind.lower() in UNKNOWN:
            continue
        bit = PLUGS.get(kind, OTHER)
        bits |= bit
        kw = re.match(r"[\d.]+", detail)
        if kw:
            power[bit] = max(power[bit], float(kw.group()))
    if not bits and "ather" in row["operator"].lower():
        bits = ATHER  # Ather Grid publishes locations only; its plug is Ather's own
    for bit in (CCS2, TYPE2, SOCKET):
        if bits & bit:
            return bits, power[bit]
    return bits, 0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--date", required=True, help="Date the dataset was compiled")
    args = parser.parse_args()
    tiles, seen, skipped = defaultdict(list), set(), 0
    with args.csv.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            lat, lng = round(float(row["lat"]), 5), round(float(row["lng"]), 5)
            if not is_public(row["access"]) or not (6 <= lat <= 38 and 68 <= lng <= 98) or (lat, lng) in seen:
                skipped += 1
                continue
            seen.add((lat, lng))
            bits, kw = plugs(row)
            operator = text(row["operator"], 60)
            price = text(row["pricing"], 24) if "₹" in row["pricing"] else ""
            tiles[f"{math.floor(lat)}_{math.floor(lng)}"].append(
                [lat, lng, text(row["name"], 90) or operator or "Charging station", operator, bits,
                 round(kw, 1) or 0, price, int(row["n_sources"] or 1)])
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    for key, rows in tiles.items():
        rows.sort()
        operators = sorted({r[3] for r in rows})
        for r in rows:
            r[3] = operators.index(r[3])
        (OUT / f"{key}.json").write_text(
            json.dumps({"ops": operators, "s": rows}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    count = sum(map(len, tiles.values()))
    index = {"date": args.date, "count": count, "license": "ODbL-1.0",
             "source": "https://github.com/reclaimchennai/india-ev-charging-dataset",
             "tiles": sorted(tiles)}
    (OUT / "index.json").write_text(json.dumps(index, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{count} stations in {len(tiles)} tiles; {skipped} restricted, duplicate or out of range")

if __name__ == "__main__":
    main()
