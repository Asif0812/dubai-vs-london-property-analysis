import os
import getpass
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import create_engine

OUT_DIR = os.path.join("..", "data", "clean")

pwd = getpass.getpass("MySQL root password: ")
engine = create_engine(f"mysql+pymysql://root:{quote_plus(pwd)}@localhost:3306/project10")

uk = pd.read_sql("SELECT sale_year, sale_month, property_type, price FROM uk_clean WHERE is_core = 1", engine)
dx = pd.read_sql("SELECT sale_year, sale_month, reg_type, price_per_sqm FROM dubai_clean WHERE is_core_psf = 1", engine)
uk["price"] = uk["price"].astype(float)
dx["price_per_sqm"] = dx["price_per_sqm"].astype(float)
print("UK core rows:", len(uk), "| Dubai core rows:", len(dx))


# ---------- 1. IQR outliers ----------
def iqr_summary(df, value, keys):
    q = df.groupby(keys)[value].quantile([0.25, 0.75]).unstack()
    q.columns = ["q1", "q3"]
    q["iqr"] = q["q3"] - q["q1"]
    q["lower_fence"] = q["q1"] - 1.5 * q["iqr"]
    q["upper_fence"] = q["q3"] + 1.5 * q["iqr"]
    q = q.reset_index()
    m = df.merge(q, on=keys)
    m["is_out"] = (m[value] > m["upper_fence"]) | (m[value] < m["lower_fence"])
    cnt = m.groupby(keys).agg(txns=(value, "size"), outliers=("is_out", "sum")).reset_index()
    out = q.merge(cnt, on=keys)
    out["outlier_pct"] = (100 * out["outliers"] / out["txns"]).round(2)
    return out


iqr_uk = iqr_summary(uk, "price", ["sale_year", "property_type"])
iqr_dx = iqr_summary(dx, "price_per_sqm", ["sale_year", "reg_type"])
iqr_uk.to_csv(os.path.join(OUT_DIR, "iqr_uk.csv"), index=False)
iqr_dx.to_csv(os.path.join(OUT_DIR, "iqr_dubai.csv"), index=False)

for name, t, seg in [("UK London", iqr_uk, "property_type"), ("Dubai", iqr_dx, "reg_type")]:
    s = t.groupby(seg)[["txns", "outliers"]].sum()
    s["outlier_pct"] = (100 * s["outliers"] / s["txns"]).round(2)
    print()
    print(f"IQR outliers, {name}:")
    print(s)

# ---------- 2. Quarterly medians, volatility, drawdown ----------
for df in (uk, dx):
    df["quarter"] = pd.to_datetime(dict(year=df["sale_year"], month=(df["sale_month"] - 1) // 3 * 3 + 1, day=1))

type_names = {"F": "Flat", "T": "Terraced", "S": "Semi-detached", "D": "Detached"}
uk["segment"] = uk["property_type"].map(type_names)
uk_all = pd.concat([uk, uk.assign(segment="All London")], ignore_index=True)
dx["segment"] = dx["reg_type"]
dx_all = pd.concat([dx, dx.assign(segment="All Dubai")], ignore_index=True)


def quarterly(df, value, city):
    q = df.groupby(["segment", "quarter"])[value].agg(median_value="median", txns="size").reset_index()
    q["city"] = city
    q = q.sort_values(["segment", "quarter"])
    q["pct_change"] = q.groupby("segment")["median_value"].pct_change()
    q["txns_pct_change"] = q.groupby("segment")["txns"].pct_change()
    return q


qs = pd.concat([quarterly(uk_all, "price", "London"), quarterly(dx_all, "price_per_sqm", "Dubai")], ignore_index=True)
qs.to_csv(os.path.join(OUT_DIR, "quarterly_stats.csv"), index=False)

rows = []
for (city, seg), g in qs.groupby(["city", "segment"]):
    s = g.sort_values("quarter")["median_value"].reset_index(drop=True)
    pc = s.pct_change().dropna()
    rows.append({
        "city": city,
        "segment": seg,
        "quarters": len(s),
        "volatility_pct": round(pc.std() * 100, 2),
        "max_drawdown_pct": round((s / s.cummax() - 1).min() * 100, 1),
        "growth_2019_2025_pct": round((s.iloc[-1] / s.iloc[0] - 1) * 100, 1),
    })
risk = pd.DataFrame(rows).sort_values("volatility_pct", ascending=False)
risk.to_csv(os.path.join(OUT_DIR, "risk_summary.csv"), index=False)
print()
print("Risk summary (quarterly median):")
print(risk.to_string(index=False))

# ---------- 3. Correlations ----------
pv = qs.pivot_table(index="quarter", columns="segment", values="pct_change")
corr = [
    ("London vs Dubai (QoQ median price change)", pv["All London"].corr(pv["All Dubai"])),
    ("Dubai Off-Plan vs Ready (QoQ median price change)", pv["Off-Plan"].corr(pv["Ready"])),
]
for seg in ["All London", "All Dubai"]:
    g = qs[qs["segment"] == seg]
    corr.append((f"{seg}: QoQ txns change vs QoQ price change", g["txns_pct_change"].corr(g["pct_change"])))
corr_df = pd.DataFrame(corr, columns=["pair", "correlation"]).round(2)
corr_df.to_csv(os.path.join(OUT_DIR, "correlations.csv"), index=False)
print()
print("Correlations:")
print(corr_df.to_string(index=False))