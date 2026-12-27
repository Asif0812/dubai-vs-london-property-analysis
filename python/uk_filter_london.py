import os
import pandas as pd

RAW_DIR = os.path.join("..", "data", "raw", "uk")
OUT_FILE = os.path.join("..", "data", "clean", "uk_london_2019_2025.csv")
LOG_FILE = os.path.join("..", "docs", "uk_filter_log.csv")

COLS = [
    "transaction_id", "price", "date_of_transfer", "postcode",
    "property_type", "old_new", "duration", "paon", "saon",
    "street", "locality", "town_city", "district", "county",
    "ppd_category", "record_status",
]

# purana output ho to hata do, warna rows double ho jaayengi
if os.path.exists(OUT_FILE):
    os.remove(OUT_FILE)

log_rows = []
first_write = True

for year in range(2019, 2026):
    path = os.path.join(RAW_DIR, f"pp-{year}.csv")

    # check: file me exactly 16 columns hain ya nahi
    probe = pd.read_csv(path, header=None, nrows=1, dtype=str)
    if probe.shape[1] != len(COLS):
        raise SystemExit(f"{path}: {probe.shape[1]} columns mile, 16 chahiye the. Ruk gaya.")

    total_rows = 0
    london_rows = 0
    london_deleted = 0

    for chunk in pd.read_csv(
        path,
        header=None,
        names=COLS,
        dtype=str,
        keep_default_na=False,
        chunksize=500_000,
    ):
        total_rows += len(chunk)
        mask = chunk["county"].str.strip().str.upper() == "GREATER LONDON"
        london = chunk[mask]
        london_rows += len(london)
        london_deleted += (london["record_status"] == "D").sum()

        london.to_csv(OUT_FILE, mode="a", header=first_write, index=False)
        first_write = False

    print(f"{year}: total {total_rows:,} | London {london_rows:,} | status D {london_deleted:,}")
    log_rows.append({
        "year": year,
        "total_rows_in_file": total_rows,
        "london_rows": london_rows,
        "london_status_D_rows": int(london_deleted),
    })

pd.DataFrame(log_rows).to_csv(LOG_FILE, index=False)
print()
print("Done. Output:", OUT_FILE)
print("Log:", LOG_FILE)