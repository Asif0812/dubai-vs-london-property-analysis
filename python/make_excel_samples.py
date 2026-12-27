import os
import pandas as pd

UK_IN = os.path.join("..", "data", "clean", "uk_london_2019_2025.csv")
DXB_IN = os.path.join("..", "data", "raw", "dubai", "dubai_sales.csv")
OUT_DIR = os.path.join("..", "excel")
N = 50000
SEED = 42

# UK London sample
uk = pd.read_csv(UK_IN, dtype=str, keep_default_na=False)
uk_s = uk.sample(n=N, random_state=SEED).sort_values("date_of_transfer")
uk_s.to_csv(os.path.join(OUT_DIR, "uk_london_sample_50k.csv"), index=False)
print("UK sample:", uk_s.shape)

# Dubai 2019-2025 sample
dx = pd.read_csv(DXB_IN, low_memory=False)
d = pd.to_datetime(dx["instance_date"], errors="coerce")
dx = dx[(d >= "2019-01-01") & (d <= "2025-12-31")]
dx_s = dx.sample(n=N, random_state=SEED).sort_values("instance_date")
dx_s.to_csv(os.path.join(OUT_DIR, "dubai_sample_50k.csv"), index=False)
print("Dubai sample:", dx_s.shape)