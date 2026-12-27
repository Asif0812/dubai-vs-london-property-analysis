import os
import shutil
import getpass
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine

OUT = os.path.join("..", "streamlit_app", "data")
PBI = os.path.join("..", "powerbi", "data")
os.makedirs(OUT, exist_ok=True)

pwd = getpass.getpass("MySQL root password: ")
engine = create_engine(f"mysql+pymysql://root:{quote_plus(pwd)}@localhost:3306/project10")

uk = pd.read_sql("SELECT sale_year, property_type, district, price FROM uk_clean WHERE is_core = 1", engine)
dx = pd.read_sql("SELECT sale_year, reg_type, area_name, price_per_sqm FROM dubai_clean WHERE is_core_psf = 1", engine)
uk["price"] = uk["price"].astype(float)
dx["price_per_sqm"] = dx["price_per_sqm"].astype(float)
uk["segment"] = uk["property_type"].map({"F": "Flat", "T": "Terraced", "S": "Semi-detached", "D": "Detached"})
dx["segment"] = dx["reg_type"]


def summarize(df, value, keys, out_name):
    return df.groupby(keys)[value].agg(txns="size", **{out_name: "median"}).reset_index()


def with_all(df, value, out_name):
    seg = summarize(df, value, ["sale_year", "segment"], out_name)
    allr = summarize(df, value, ["sale_year"], out_name)
    allr["segment"] = "All"
    return pd.concat([allr, seg], ignore_index=True)


def clean_name(s):
    return (
        s.str.title()
        .str.replace(" And ", " and ", regex=False)
        .str.replace(" Upon ", " upon ", regex=False)
        .str.replace(" Of ", " of ", regex=False)
    )


files = {
    "uk_year_type.csv": with_all(uk, "price", "median_price"),
    "dxb_year_type.csv": with_all(dx, "price_per_sqm", "median_psm"),
    "uk_district_year.csv": summarize(uk, "price", ["sale_year", "district"], "median_price"),
    "dxb_area_year.csv": summarize(dx, "price_per_sqm", ["sale_year", "area_name"], "median_psm"),
}
files["uk_district_year.csv"]["district"] = clean_name(files["uk_district_year.csv"]["district"])

m_uk = pd.read_sql("SELECT sale_year, sale_month, COUNT(*) AS txns FROM uk_clean GROUP BY sale_year, sale_month", engine)
m_uk["city"] = "London"
m_dx = pd.read_sql("SELECT sale_year, sale_month, COUNT(*) AS txns FROM dubai_clean GROUP BY sale_year, sale_month", engine)
m_dx["city"] = "Dubai"
files["monthly_txns.csv"] = pd.concat([m_uk, m_dx], ignore_index=True)

for name, df in files.items():
    df.to_csv(os.path.join(OUT, name), index=False)
    print(f"{name}: {len(df)} rows")

for name in ["risk_summary.csv", "correlations.csv", "dq_log.csv"]:
    shutil.copy(os.path.join(PBI, name), os.path.join(OUT, name))
    print(f"{name}: copied")