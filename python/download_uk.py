import os
import requests

BASE = "https://price-paid-data.publicdata.landregistry.gov.uk"
OUT_DIR = os.path.join("..", "data", "raw", "uk")

for year in range(2019, 2026):
    fname = f"pp-{year}.csv"
    path = os.path.join(OUT_DIR, fname)

    if os.path.exists(path):
        print(f"{fname} pehle se hai, skip")
        continue

    print(f"Download ho raha hai: {fname}")
    r = requests.get(f"{BASE}/{fname}", stream=True, timeout=60)
    if r.status_code != 200:
        print(f"  FAIL: status {r.status_code}. Ye file manual download karni padegi")
        continue

    with open(path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
    print(f"  Done: {os.path.getsize(path) / 1_000_000:.0f} MB")