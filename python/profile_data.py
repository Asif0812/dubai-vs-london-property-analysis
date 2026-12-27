import os
import pandas as pd

UK = os.path.join("..", "data", "clean", "uk_london_2019_2025.csv")
DXB = os.path.join("..", "data", "raw", "dubai", "dubai_sales.csv")
PCT = [0.01, 0.25, 0.5, 0.75, 0.99]


def line(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ---------------- UK LONDON ----------------
uk = pd.read_csv(UK, dtype=str, keep_default_na=False)
uk["price_num"] = pd.to_numeric(uk["price"], errors="coerce")
uk["date"] = pd.to_datetime(uk["date_of_transfer"], errors="coerce")

line("UK LONDON: shape")
print(uk.shape)

line("UK: khaali (empty) values per column")
print((uk == "").sum())

line("UK: duplicate transaction_id")
print(uk["transaction_id"].duplicated().sum())

line("UK: price")
print(uk["price_num"].describe(percentiles=PCT))
print("price <= 10,000:", (uk["price_num"] <= 10000).sum())
print("price >= 20,000,000:", (uk["price_num"] >= 20000000).sum())

line("UK: date")
print("min:", uk["date"].min(), "| max:", uk["date"].max(), "| parse fail:", uk["date"].isna().sum())
print(uk.groupby(uk["date"].dt.year).size())

for col in ["property_type", "old_new", "duration", "ppd_category", "record_status"]:
    line(f"UK: {col}")
    print(uk[col].value_counts())

# ---------------- DUBAI 2019-2025 ----------------
dx = pd.read_csv(DXB, low_memory=False)
dx["date"] = pd.to_datetime(dx["instance_date"], errors="coerce")
dx = dx[(dx["date"] >= "2019-01-01") & (dx["date"] <= "2025-12-31")]

line("DUBAI 2019-2025: shape")
print(dx.shape)
print(dx.groupby(dx["date"].dt.year).size())

for col in ["reg_type_label", "property_type_label", "property_sub_type",
            "usage_label", "procedure_name_en", "quality_flags"]:
    line(f"DUBAI: {col}")
    print(dx[col].value_counts(dropna=False).head(15))

line("DUBAI: price_aed")
print(dx["price_aed"].describe(percentiles=PCT))
print("price_aed < 10,000:", (dx["price_aed"] < 10000).sum())

line("DUBAI: area_sqm")
print(dx["area_sqm"].describe(percentiles=PCT))
print("area_sqm <= 10:", (dx["area_sqm"] <= 10).sum())

line("DUBAI: missing values")
print(dx.isna().sum())

line("DUBAI: duplicate transaction_id")
print(dx["transaction_id"].duplicated().sum())