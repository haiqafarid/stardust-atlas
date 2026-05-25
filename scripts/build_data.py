#!/usr/bin/env python3
"""
Fetch main-belt asteroid data from NASA/JPL SBDB Query API and emit
clean asteroids.json + asteroids.csv into the project's public/ folder.

Usage:  python scripts/build_data.py
"""
import json
import re
import csv
import os
import urllib.request

API_URL = (
    "https://ssd-api.jpl.nasa.gov/sbdb_query.api"
    "?fields=full_name,a,e,i,om,w,ma,epoch,H,diameter"
    "&full-prec=true&limit=200&sb-class=MBA"
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PUBLIC = os.path.join(ROOT, "public")
os.makedirs(PUBLIC, exist_ok=True)

NAME_RE = re.compile(r"^\s*(\d+)\s+([A-Za-z][^()]*?)\s*\(([^)]+)\)\s*$")


def parse_row(row):
    full_name, a, e, i, om, w, ma, epoch, H, diameter = row
    m = NAME_RE.match(full_name)
    if m:
        number = int(m.group(1))
        name = m.group(2).strip()
        designation = m.group(3).strip()
    else:
        number, name, designation = None, full_name.strip(), ""

    def fnum(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None

    return {
        "id": number,
        "name": name,
        "designation": designation,
        "full_name": full_name.strip(),
        "a": fnum(a),
        "e": fnum(e),
        "i": fnum(i),
        "om": fnum(om),
        "w": fnum(w),
        "ma": fnum(ma),
        "epoch": fnum(epoch),
        "H": fnum(H),
        "diameter": fnum(diameter),
    }


def main():
    raw_path = os.path.join(HERE, "raw_sbdb.json")
    if os.path.exists(raw_path):
        with open(raw_path) as f:
            raw = json.load(f)
        print(f"loaded cached raw response ({len(raw['data'])} rows)")
    else:
        print(f"fetching {API_URL}")
        with urllib.request.urlopen(API_URL) as resp:
            raw = json.load(resp)
        with open(raw_path, "w") as f:
            json.dump(raw, f)
        print(f"cached raw response -> {raw_path}")

    rows = [parse_row(r) for r in raw["data"]]

    out_json = os.path.join(PUBLIC, "asteroids.json")
    with open(out_json, "w") as f:
        json.dump(
            {
                "source": raw["signature"]["source"],
                "fetched_fields": raw["fields"],
                "count": len(rows),
                "total_available": raw.get("count"),
                "asteroids": rows,
            },
            f,
            indent=2,
        )
    print(f"wrote {out_json} ({len(rows)} asteroids)")

    out_csv = os.path.join(PUBLIC, "asteroids.csv")
    fieldnames = [
        "id", "name", "designation", "full_name",
        "a", "e", "i", "om", "w", "ma", "epoch", "H", "diameter",
    ]
    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"wrote {out_csv}")


if __name__ == "__main__":
    main()
