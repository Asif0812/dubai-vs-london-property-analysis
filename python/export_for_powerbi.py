import os
import shutil
import getpass
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine

OUT = os.path.join("..", "powerbi", "data")
os.makedirs(OUT, exist_ok=True)

pwd = getpass.getpass("MySQL root password: ")
engine = create_engine(f"mysql+pymysql://root:{quote_plus(pwd)}@localhost:3306/project10")


def n(sql):
    return int(pd.read_sql(sql, engine).iloc[0, 0])


# ---- UK ----
uk = pd.read_sql(
    "SELECT transaction_id, sale_date, sale_year, sale_month, district, property_type, is_new, tenure, "
    "ppd_category, price, flag_price_low, flag_cat_b, flag_type_o, flag_price_high, is_core FROM uk_clean",
    engine,
)
uk["property_type_name"] = uk["property_type"].map(
    {"F": "Flat", "T": "Terraced", "S": "Semi-detached", "D": "Detached", "O": "Other"}
)
uk.to_csv(os.path.join(OUT, "uk_clean.csv"), index=False)
print("uk_clean.csv:", len(uk), "rows")

# ---- Dubai ----
dx = pd.read_sql(
    "SELECT transaction_id, sale_date, sale_year, sale_month, reg_type, area_name, property_type_label, "
    "usage_label, area_sqm, price_aed, quality_flags, flag_price_floor, flag_area_range, flag_psf_outlier, "
    "flag_not_home, is_core_psf, price_per_sqm FROM dubai_clean",
    engine,
)
dx.to_csv(os.path.join(OUT, "dubai_clean.csv"), index=False)
print("dubai_clean.csv:", len(dx), "rows")

# ---- Data quality log ----
stg_uk = n("SELECT COUNT(*) FROM stg_uk_london")
stg_dx = n("SELECT COUNT(*) FROM stg_dubai_sales")
uk_total = n("SELECT COUNT(*) FROM uk_clean")
uk_core = n("SELECT SUM(is_core) FROM uk_clean")
dx_total = n("SELECT COUNT(*) FROM dubai_clean")
dx_core = n("SELECT SUM(is_core_psf) FROM dubai_clean")

log = [
    ("UK London", "1. Rows loaded (Greater London, 2019-2025)", stg_uk, "HM Land Registry yearly files, London filter"),
    ("UK London", "2. Delete-marked rows (status D)", n("SELECT COUNT(*) FROM stg_uk_london WHERE record_status = 'D'"), "Yearly files already apply changes"),
    ("UK London", "3. Duplicate transaction IDs", n("SELECT COUNT(*) - COUNT(DISTINCT transaction_id) FROM stg_uk_london"), "None found"),
    ("UK London", "4. Price <= 10,000 (flagged)", n("SELECT SUM(flag_price_low) FROM uk_clean"), "Nominal or non-market sales"),
    ("UK London", "5. Category B (flagged)", n("SELECT SUM(flag_cat_b) FROM uk_clean"), "Repossessions, buy-to-let, non-private buyers"),
    ("UK London", "6. Property type Other (flagged)", n("SELECT SUM(flag_type_o) FROM uk_clean"), "Non-residential, not comparable with homes"),
    ("UK London", "7. Price >= 20,000,000 (watch only)", n("SELECT SUM(flag_price_high) FROM uk_clean"), "Kept, possible prime London sales"),
    ("UK London", "8. Excluded from core price analysis", uk_total - uk_core, "Rules overlap, mostly inside Category B"),
    ("UK London", "9. Core rows", uk_core, "Used for price analysis"),
    ("Dubai", "1. Rows in source file (1975-2026)", stg_dx, "Dubai Real Estate Data, derived from DLD open data"),
    ("Dubai", "2. Outside 2019-2025 window", stg_dx - dx_total, "Date window filter"),
    ("Dubai", "3. Rows in window", dx_total, "Used for volume analysis"),
    ("Dubai", "4. Publisher flag: price floor", n("SELECT SUM(flag_price_floor) FROM dubai_clean"), "Price missing or <= AED 10,000, kept and flagged"),
    ("Dubai", "5. Publisher flag: area range", n("SELECT SUM(flag_area_range) FROM dubai_clean"), "Area outside 5 to 100,000 sqm, kept and flagged"),
    ("Dubai", "6. Publisher flag: price per sqft outlier", n("SELECT SUM(flag_psf_outlier) FROM dubai_clean"), "Outside P1-P99 of its group, kept and flagged"),
    ("Dubai", "7. Any publisher flag", n("SELECT SUM(quality_flags > 0) FROM dubai_clean"), "Rows can have more than one flag"),
    ("Dubai", "8. Not a residential Unit or Villa", n("SELECT SUM(flag_not_home) FROM dubai_clean"), "Land, Building, Commercial, Other"),
    ("Dubai", "9. Core rows (price per sqm)", dx_core, "Flags = 0 and residential Unit or Villa"),
]
pd.DataFrame(log, columns=["dataset", "step", "rows", "note"]).to_csv(os.path.join(OUT, "dq_log.csv"), index=False)
print("dq_log.csv:", len(log), "rows")

# ---- Python outputs ----
for f in ["risk_summary.csv", "correlations.csv", "quarterly_stats.csv"]:
    shutil.copy(os.path.join("..", "data", "clean", f), os.path.join(OUT, f))
print("Done. Files in", OUT)