import calendar
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="London vs Dubai Property Market", page_icon="🏙️", layout="wide",
                   initial_sidebar_state="collapsed")

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PURPLE, TEAL, LIGHT_TEAL, RED = "#8F88E8", "#2BB88A", "#9FE1CB", "#E06C75"
HIGHLIGHT = "#E5E7EB"
RATES_DATE = "19 Dec 2026"
FX_DEFAULT = 4.69015


@st.cache_data
def load(name):
    return pd.read_csv(os.path.join(DATA, name))


uk_yt = load("uk_year_type.csv")
dx_yt = load("dxb_year_type.csv")
uk_dist = load("uk_district_year.csv")
dx_area = load("dxb_area_year.csv")
monthly = load("monthly_txns.csv")
risk = load("risk_summary.csv")
corr = load("correlations.csv")
dq = load("dq_log.csv")

YEARS = sorted(int(y) for y in uk_yt["sale_year"].unique())
UK_SEGS = ["All", "Flat", "Terraced", "Semi-detached", "Detached"]
DX_SEGS = ["All", "Off-Plan", "Ready"]

# ---------------- state (slicers) ----------------
for k, v in {"year": YEARS[-1], "uk_seg": "All", "dx_seg": "All", "sel_area": None, "sel_borough": None, "rv": 0}.items():
    st.session_state.setdefault(k, v)


def reset_filters():
    st.session_state["year"] = YEARS[-1]
    st.session_state["uk_seg"] = "All"
    st.session_state["dx_seg"] = "All"
    st.session_state["sel_area"] = None
    st.session_state["sel_borough"] = None
    st.session_state["rv"] += 1


def clicked(key):
    sel = st.session_state.get(key)
    if not sel:
        return None
    pts = sel["selection"]["points"]
    return pts[0] if pts else None


# click callbacks: chart par click -> slicer ki value badalti hai
def cb_year(key):
    def _cb():
        p = clicked(key)
        if p and p.get("x") is not None and int(p["x"]) in YEARS:
            st.session_state["year"] = int(p["x"])
    return _cb


def cb_uk_type(key):
    def _cb():
        p = clicked(key)
        if p and p.get("y") in UK_SEGS:
            st.session_state["uk_seg"] = p["y"]
    return _cb


def cb_dx_line(key):
    def _cb():
        p = clicked(key)
        if p:
            if p.get("x") is not None and int(p["x"]) in YEARS:
                st.session_state["year"] = int(p["x"])
            if p.get("curve_number") in (0, 1):
                st.session_state["dx_seg"] = DX_SEGS[1 + p["curve_number"]]
    return _cb


def cb_pick(key, state_key):
    def _cb():
        p = clicked(key)
        if p and p.get("y"):
            st.session_state[state_key] = p["y"]
    return _cb


# ---------------- helpers ----------------
def style(fig, title, height=340):
    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
    )
    fig.update_xaxes(gridcolor="#3A4866")
    fig.update_yaxes(gridcolor="#3A4866")
    return fig


def pick(df, segment, year, col):
    r = df[(df["segment"] == segment) & (df["sale_year"] == year)]
    return float(r[col].iloc[0]) if len(r) else None


def growth(df, segment, year, col):
    cur, base = pick(df, segment, year, col), pick(df, segment, YEARS[0], col)
    return None if cur is None or base is None else (cur / base - 1) * 100


def fmt(value, pattern):
    return "n/a" if value is None else pattern.format(value)


def sdlt_base(price):
    bands = [(0, 0.0), (125_000, 0.02), (250_000, 0.05), (925_000, 0.10), (1_500_000, 0.12)]
    tax = 0.0
    for i, (low, rate) in enumerate(bands):
        high = bands[i + 1][0] if i + 1 < len(bands) else float("inf")
        if price > low:
            tax += (min(price, high) - low) * rate
    return tax


def dubai_costs(price_aed, agent=True):
    trustee = (4000 if price_aed >= 500_000 else 2000) * 1.05
    return {
        "DLD transfer fee (4%)": price_aed * 0.04,
        "Trustee fee (incl. VAT)": trustee,
        "Title deed and admin": 580.0,
        "Agent commission (2% + VAT)": price_aed * 0.02 * 1.05 if agent else 0.0,
    }


def default_cost_pcts():
    price = 500_000
    london = (sdlt_base(price) + price * 0.02) / price * 100
    aed = price * FX_DEFAULT
    dubai = sum(dubai_costs(aed).values()) / aed * 100
    return london, dubai


def heat(city, color):
    d = monthly[monthly["city"] == city].pivot(index="sale_month", columns="sale_year", values="txns")
    d.index = [calendar.month_abbr[int(m)] for m in d.index]
    fig = px.imshow(d, aspect="auto", text_auto=",d", color_continuous_scale=[[0, "#243049"], [1, color]])
    fig.update_xaxes(type="category", side="top", title="")
    fig.update_yaxes(title="")
    fig.update_coloraxes(showscale=False)
    return style(fig, f"{city}: transactions by month and year", height=430)


def top_bar(df, name_col, value_col, year, n, min_txns, color, title, prefix, selected=None):
    d = df[(df["sale_year"] == year) & (df["txns"] >= min_txns)].nlargest(n, value_col).sort_values(value_col)
    fig = px.bar(d, x=value_col, y=name_col, orientation="h")
    fig.update_traces(
        marker_color=[HIGHLIGHT if v == selected else color for v in d[name_col]],
        texttemplate=prefix + "%{x:,.0f}", textposition="outside",
        selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
    )
    fig.update_xaxes(title="")
    fig.update_yaxes(title="")
    return style(fig, title, height=420)


FOOTER = (
    "Contains HM Land Registry data © Crown copyright and database right 2021. "
    "This data is licensed under the Open Government Licence v3.0. "
    "Dubai: Dubai Real Estate Data, derived from Dubai Land Department open data (CC BY 4.0)."
)

# ---------------- header and slicers ----------------
rv = st.session_state["rv"]
st.title("London vs Dubai Property Market Intelligence")
st.caption("2019 to 2025 | medians on core rows | pick a value in a slicer, or click a bar or point in a chart to filter")

s1, s2, s3, s4 = st.columns([1, 2, 2, 1])
s1.selectbox("Year", YEARS, key="year")
s2.selectbox("UK property type", UK_SEGS, key="uk_seg")
s3.selectbox("Dubai type", DX_SEGS, key="dx_seg")
s4.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
s4.button("Reset filters", on_click=reset_filters)

year, uk_seg, dx_seg = st.session_state["year"], st.session_state["uk_seg"], st.session_state["dx_seg"]

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Deep Dive", "Buying cost", "Methods"])

# ---------------- Overview ----------------
with tab1:
    uk_med = pick(uk_yt, uk_seg, year, "median_price")
    dx_med = pick(dx_yt, dx_seg, year, "median_psm")
    off, rdy = pick(dx_yt, "Off-Plan", year, "median_psm"), pick(dx_yt, "Ready", year, "median_psm")
    prem = (off / rdy - 1) * 100 if off and rdy else None
    lon_pct, dub_pct = default_cost_pcts()

    c = st.columns(6)
    c[0].metric("UK median price", fmt(uk_med, "£{:,.0f}"))
    c[1].metric("UK vs 2019", fmt(growth(uk_yt, uk_seg, year, "median_price"), "{:+.1f}%"))
    c[2].metric("Dubai AED per sqm", fmt(dx_med, "{:,.0f}"))
    c[3].metric("Dubai vs 2019", fmt(growth(dx_yt, dx_seg, year, "median_psm"), "{:+.1f}%"))
    c[4].metric("Off-plan premium", fmt(prem, "{:+.1f}%"))
    c[5].metric("Extra buying cost", f"{lon_pct:.1f}% vs {dub_pct:.1f}%")
    st.caption(f"Filters: Year {year} | UK: {uk_seg} | Dubai: {dx_seg}. "
               "Extra buying cost = GBP 500,000 purchase by a non-UK resident (see Buying cost tab).")

    a, b = st.columns(2)

    uk_s = uk_yt[uk_yt["segment"] == uk_seg].sort_values("sale_year")
    dx_s = dx_yt[dx_yt["segment"] == dx_seg].sort_values("sale_year")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=uk_s["sale_year"], y=uk_s["median_price"] / uk_s["median_price"].iloc[0] * 100,
                             name=f"London ({uk_seg})", mode="lines+markers", line=dict(color=PURPLE, width=3)))
    fig.add_trace(go.Scatter(x=dx_s["sale_year"], y=dx_s["median_psm"] / dx_s["median_psm"].iloc[0] * 100,
                             name=f"Dubai ({dx_seg})", mode="lines+markers", line=dict(color=TEAL, width=3)))
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[80, 190])
    k = f"c_index_{rv}"
    a.plotly_chart(style(fig, "Price index (2019 = 100): click a point to pick the year"),
                   key=k, on_select=cb_year(k), selection_mode="points")

    uk_all = uk_yt[uk_yt["segment"] == "All"]
    dx_all = dx_yt[dx_yt["segment"] == "All"]
    fig = go.Figure()
    fig.add_bar(x=uk_all["sale_year"], y=uk_all["txns"], name="London", marker_color=PURPLE)
    fig.add_bar(x=dx_all["sale_year"], y=dx_all["txns"], name="Dubai", marker_color=TEAL)
    fig.update_layout(barmode="group")
    fig.update_traces(selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)))
    fig.update_xaxes(dtick=1)
    k = f"c_txns_{rv}"
    b.plotly_chart(style(fig, "Core transactions by year: click a bar to pick the year"),
                   key=k, on_select=cb_year(k), selection_mode="points")

    a, b = st.columns(2)
    d = uk_yt[(uk_yt["sale_year"] == year) & (uk_yt["segment"] != "All")].sort_values("median_price")
    fig = px.bar(d, x="median_price", y="segment", orientation="h")
    fig.update_traces(marker_color=[HIGHLIGHT if s == uk_seg else PURPLE for s in d["segment"]],
                      texttemplate="£%{x:,.0f}", textposition="outside",
                      selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)))
    fig.update_xaxes(title="")
    fig.update_yaxes(title="")
    k = f"c_uktype_{rv}"
    a.plotly_chart(style(fig, f"UK median price by type, {year}: click a bar to filter"),
                   key=k, on_select=cb_uk_type(k), selection_mode="points")

    d = dx_yt[dx_yt["segment"] != "All"]
    fig = px.line(d, x="sale_year", y="median_psm", color="segment", markers=True,
                  category_orders={"segment": ["Off-Plan", "Ready"]},
                  color_discrete_map={"Off-Plan": TEAL, "Ready": LIGHT_TEAL})
    fig.update_traces(line=dict(width=3), marker=dict(size=9))
    if dx_seg != "All":
        fig.update_traces(line=dict(width=6), selector=dict(name=dx_seg))
    fig.update_xaxes(dtick=1, title="")
    fig.update_yaxes(title="")
    k = f"c_dxline_{rv}"
    b.plotly_chart(style(fig, "Dubai median AED per sqm: click a point to pick type and year"),
                   key=k, on_select=cb_dx_line(k), selection_mode="points")

# ---------------- Deep Dive ----------------
with tab2:
    a, b = st.columns(2)
    a.plotly_chart(heat("London", PURPLE), key=f"h_uk_{rv}")
    b.plotly_chart(heat("Dubai", TEAL), key=f"h_dx_{rv}")

    uk_a = uk_yt[uk_yt["segment"] == "All"].sort_values("sale_year")
    dx_a = dx_yt[dx_yt["segment"] == "All"].sort_values("sale_year")
    fig = go.Figure()
    fig.add_bar(x=uk_a["sale_year"][1:], y=(uk_a["median_price"].pct_change() * 100)[1:], name="London", marker_color=PURPLE)
    fig.add_bar(x=dx_a["sale_year"][1:], y=(dx_a["median_psm"].pct_change() * 100)[1:], name="Dubai", marker_color=TEAL)
    fig.update_layout(barmode="group")
    fig.update_traces(selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)))
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(ticksuffix="%")
    k = f"c_yoy_{rv}"
    st.plotly_chart(style(fig, "Year-on-year change in median price: click a bar to pick the year"),
                    key=k, on_select=cb_year(k), selection_mode="points")

    st.subheader(f"Top areas and boroughs, {year}")
    n = st.slider("How many to show", 5, 15, 10)
    min_txns = st.slider("Minimum core sales in the year", 50, 500, 200, step=50)
    a, b = st.columns(2)
    k1, k2 = f"c_area_{rv}", f"c_boro_{rv}"
    a.plotly_chart(top_bar(dx_area, "area_name", "median_psm", year, n, min_txns, TEAL,
                           "Top Dubai areas: click a bar", "", st.session_state["sel_area"]),
                   key=k1, on_select=cb_pick(k1, "sel_area"), selection_mode="points")
    b.plotly_chart(top_bar(uk_dist, "district", "median_price", year, n, min_txns, PURPLE,
                           "Top London boroughs: click a bar", "£", st.session_state["sel_borough"]),
                   key=k2, on_select=cb_pick(k2, "sel_borough"), selection_mode="points")

    a, b = st.columns(2)
    if st.session_state["sel_area"]:
        d = dx_area[dx_area["area_name"] == st.session_state["sel_area"]].sort_values("sale_year")
        fig = px.line(d, x="sale_year", y="median_psm", markers=True, color_discrete_sequence=[TEAL])
        fig.update_xaxes(dtick=1, title="")
        fig.update_yaxes(title="")
        a.plotly_chart(style(fig, f"{st.session_state['sel_area']}: median AED per sqm", height=300), key=f"t_area_{rv}")
    else:
        a.info("Click a bar in 'Top Dubai areas' to see that area's price trend.")
    if st.session_state["sel_borough"]:
        d = uk_dist[uk_dist["district"] == st.session_state["sel_borough"]].sort_values("sale_year")
        fig = px.line(d, x="sale_year", y="median_price", markers=True, color_discrete_sequence=[PURPLE])
        fig.update_xaxes(dtick=1, title="")
        fig.update_yaxes(title="")
        b.plotly_chart(style(fig, f"{st.session_state['sel_borough']}: median price", height=300), key=f"t_boro_{rv}")
    else:
        b.info("Click a bar in 'Top London boroughs' to see that borough's price trend.")

    st.subheader("Risk and correlation")
    a, b = st.columns(2)
    r = risk.copy()
    r["max_drawdown_abs"] = r["max_drawdown_pct"].abs()
    fig = px.scatter(r, x="volatility_pct", y="growth_2019_2025_pct", color="city", size="max_drawdown_abs",
                     text="segment", size_max=40, color_discrete_map={"London": PURPLE, "Dubai": TEAL},
                     labels={"volatility_pct": "Volatility (std dev of quarterly change, %)",
                             "growth_2019_2025_pct": "Growth 2019 to 2025 (%)"})
    fig.update_traces(textposition="top center")
    a.plotly_chart(style(fig, "Risk vs growth (bubble size = max drawdown)", height=420), key=f"c_risk_{rv}")

    c = corr.copy()
    c["direction"] = c["correlation"].apply(lambda v: "positive" if v >= 0 else "negative")
    fig = px.bar(c, x="correlation", y="pair", orientation="h", color="direction",
                 color_discrete_map={"positive": TEAL, "negative": RED})
    fig.update_traces(texttemplate="%{x:.2f}", textposition="outside")
    fig.update_xaxes(range=[-1, 1], title="")
    fig.update_yaxes(title="")
    fig.update_layout(showlegend=False)
    b.plotly_chart(style(fig, "Correlations (quarterly changes)", height=420), key=f"c_corr_{rv}")
    st.dataframe(risk, hide_index=True)

# ---------------- Buying cost ----------------
with tab3:
    st.caption(f"Rates checked on {RATES_DATE}: gov.uk (Stamp Duty Land Tax), Dubai Land Department and trustee fee guides.")
    left, right = st.columns([1, 2])
    price = left.number_input("London purchase price (GBP)", min_value=50_000, max_value=20_000_000, value=500_000, step=10_000)
    fx = left.number_input("FX rate (AED per 1 GBP)", min_value=1.0, max_value=10.0, value=FX_DEFAULT, step=0.01, format="%.5f")
    nonres = left.checkbox("UK buyer is non-UK resident (+2%)", value=True)
    extra = left.checkbox("Additional UK property (+5%)", value=False)
    agent = left.checkbox("Dubai: include agent commission", value=True)

    sdlt = sdlt_base(price)
    surcharge = price * (0.05 * extra + 0.02 * nonres)
    uk_extra = sdlt + surcharge
    aed = price * fx
    dxb = dubai_costs(aed, agent)
    dxb_extra = sum(dxb.values())

    m = right.columns(3)
    m[0].metric("London extra costs", f"£{uk_extra:,.0f}", f"{uk_extra / price * 100:.1f}% of price", delta_color="off")
    m[1].metric("Dubai extra costs", f"AED {dxb_extra:,.0f}", f"{dxb_extra / aed * 100:.1f}% of price", delta_color="off")
    m[2].metric("Dubai total in GBP", f"£{(aed + dxb_extra) / fx:,.0f}", f"London total £{price + uk_extra:,.0f}", delta_color="off")

    a, b = st.columns(2)
    uk_rows = pd.DataFrame({"Item": ["Stamp duty (bands)", "Surcharges", "Total extra costs", "Total cost to buy"],
                            "GBP": [f"{sdlt:,.0f}", f"{surcharge:,.0f}", f"{uk_extra:,.0f}", f"{price + uk_extra:,.0f}"]})
    dx_rows = pd.DataFrame({"Item": list(dxb.keys()) + ["Total extra costs", "Total cost to buy"],
                            "AED": [f"{v:,.0f}" for v in dxb.values()] + [f"{dxb_extra:,.0f}", f"{aed + dxb_extra:,.0f}"]})
    a.subheader("London")
    a.dataframe(uk_rows, hide_index=True)
    b.subheader("Dubai")
    b.dataframe(dx_rows, hide_index=True)

    fig = go.Figure(go.Bar(x=["London", "Dubai"], y=[uk_extra / price * 100, dxb_extra / aed * 100],
                           marker_color=[PURPLE, TEAL],
                           text=[f"{uk_extra / price * 100:.1f}%", f"{dxb_extra / aed * 100:.1f}%"], textposition="outside"))
    fig.update_yaxes(ticksuffix="%")
    st.plotly_chart(style(fig, "Extra costs as % of purchase price", height=320), key="c_cost")
    st.caption("Not included: first-time buyer relief, legal and survey fees, mortgage costs, off-plan developer-direct fees. "
               "Title deed fee sources differ (AED 580 used).")

# ---------------- Methods ----------------
with tab4:
    show = dq.copy()
    show["order"] = show["dataset"].map({"UK London": 0, "Dubai": 1})
    show["n"] = show["step"].str.extract(r"^(\d+)")[0].astype(int)
    show = show.sort_values(["order", "n"]).drop(columns=["order", "n"])
    show["rows"] = show["rows"].map(lambda v: f"{int(v):,}")
    show.columns = ["Dataset", "Step", "Rows", "Note"]
    st.subheader("Data quality log")
    st.dataframe(show, hide_index=True)

    st.subheader("How the numbers are built")
    st.markdown(
        "- Core rows are used for price analysis. UK core: price above £10,000, Category A, not property type Other "
        "(625,403 of 787,609 rows). Dubai core: no quality flags and residential Unit or Villa (614,718 of 750,940 rows). "
        "Transaction counts use all rows.\n"
        "- No row was deleted. Rows are flagged, so every exclusion is counted in the log.\n"
        "- Prices use medians, because a few very expensive sales pull averages up.\n"
        "- Price index = median of the year ÷ median of 2019 × 100. London and Dubai are compared by index and growth %, "
        "never by raw GBP vs AED.\n"
        "- Dubai price per sqm = price ÷ area in sqm. London data has no floor area, so there is no price per sqm for London.\n"
        "- Risk = standard deviation of quarterly median change (28 quarters). Max drawdown = biggest fall from an earlier peak.\n"
        "- IQR outliers (1.5 × IQR, by year and segment) are reported, not removed: 7.5% to 9.0% in London and 2.6% to 3.4% in Dubai."
    )
    st.subheader("Limitations and assumptions")
    st.markdown(
        "- Dubai data covers registered sales only (no rentals or mortgages).\n"
        "- London's March 2025 spike and April 2025 dip coincide with the stamp duty change of 1 April 2025.\n"
        "- Dubai area names are Dubai Land Department zone names, not marketing names.\n"
        f"- Buying cost rates checked on {RATES_DATE}. Past prices do not predict future returns; this is an analysis of "
        "registered sales, not financial advice."
    )

st.divider()
st.caption(FOOTER)