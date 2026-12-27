\# Dubai vs London Property Market Intelligence (2019 to 2025)



How did property prices move in Dubai and London, which segment is riskier, what is the seasonality, and what does it cost to buy? Built on real government open data, with Excel, MySQL, Python, Power BI and Streamlit.



\*\*Live app:\*\* https://dubai-vs-london-property-analysis.streamlit.app/

\*\*Memo:\*\* \[1-page recommendation memo](docs/Dubai\_vs\_London\_Recommendation\_Memo.pdf)



\## Key findings (2019 to 2025)



| Metric | London | Dubai |

|---|---|---|

| Median price | £475,000 to £530,000 | AED 10,462 to 18,150 per sqm |

| Growth | +11.6% | +73.5% |

| Volatility (std dev of quarterly change) | 3.2% | 6.7% |

| Worst fall from a peak | -5.3% | -17.5% |

| Extra buying cost (non-resident, £500,000 or equivalent) | 5.0% | 6.3% (4.2% without agent) |



\- Dubai off-plan sells at a 33% premium per sqm in 2025, but is twice as volatile as ready homes (9.2% vs 4.8%) and fell up to 25% from a peak (ready: 12%).

\- London prices have been flat since 2022 (£525,000 to £530,000). Houses gained 21% to 28%, flats about 2% (first to last quarter).

\- London's March 2025 spike (19,807 sales) and April dip (4,207) coincide with the 1 April 2025 stamp duty change.

\- London and Dubai quarterly price changes move in opposite directions (correlation -0.49), but 28 quarters is a small sample.



\## Screenshots



!\[Power BI overview](docs/screenshots/powerbi\_overview.png)

!\[Power BI deep dive](docs/screenshots/powerbi\_deep\_dive.png)

!\[Power BI methods](docs/screenshots/powerbi\_methods.png)

!\[Excel dashboard](docs/screenshots/excel\_dashboard.png)

!\[Streamlit app](docs/screenshots/streamlit\_app.png)



\## What each tool does



\- \*\*Excel:\*\* Power Query cleaning on 50,000-row samples, 5 pivot tables, median, price index and YoY formulas, XLOOKUP, a buying cost calculator, and a KPI dashboard.

\- \*\*MySQL:\*\* staging and clean tables, CTEs, window functions (median with ROW\_NUMBER, LAG, rolling average, RANK, NTILE) and a JOIN, on the full data.

\- \*\*Python:\*\* chunked loading of 7 yearly files (1.2 GB), London filter, profiling, IQR outliers, volatility, drawdown, correlation, exports.

\- \*\*Power BI:\*\* data model with a calendar table, DAX measures, 3 interactive pages (Overview, Deep Dive, Methods).

\- \*\*Streamlit:\*\* interactive app with slicers, click-to-filter charts and a live buying cost calculator.



\## Method highlights



\- 787,609 London sales and 750,940 Dubai registered sales (2019 to 2025). Nothing is deleted: rows are flagged and every exclusion is counted in a data quality log.

\- Core rows for price analysis: London = price above £10,000, Category A, not property type Other (625,403 rows). Dubai = no quality flags, residential Unit or Villa (614,718 rows).

\- Medians, not averages. London and Dubai are compared with a price index (2019 = 100) and growth %, never raw GBP vs AED. FX is used only in the buying cost comparison.

\- London data has no floor area, so price per sqm exists only for Dubai.



\## Project structure



```

python/         download, London filter, profiling, risk analysis, exports

sql/            MySQL scripts 01 to 08 (staging, load, clean tables, analysis queries)

excel/          project10\_analysis.xlsx

powerbi/        Power BI theme

streamlit\_app/  Streamlit app (data folder holds small summary tables)

docs/           memo, data quality notes, screenshots

data/clean/     small analysis outputs (risk, correlations, IQR)

```



\## How to reproduce



Raw data files are not in this repo because of their size.



1\. Download the HM Land Registry yearly files (2019 to 2025) with `python/download\_uk.py`.

2\. Download the Dubai sales CSV from Dubai Real Estate Data (Kaggle or Hugging Face) and save it as `data/raw/dubai/dubai\_sales.csv`.

3\. Run `python/uk\_filter\_london.py`.

4\. In MySQL, run `sql/01` to `sql/05` (edit the file paths in `02\_load\_data.sql`), then `sql/08\_analysis\_queries.sql`.

5\. Run `python/analysis\_risk.py`, `export\_for\_powerbi.py` and `export\_for\_streamlit.py`.

6\. App: `cd streamlit\_app`, `pip install -r requirements.txt`, `streamlit run app.py`.



\## Data sources and licences



\- UK: HM Land Registry Price Paid Data. Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.

\- Dubai: Dubai Real Estate Data, derived from Dubai Land Department open data (CC BY 4.0).



\## Limitations



\- Dubai data covers registered sales only (no rentals or mortgages). Rental yields, mortgage rates and off-plan completion risk are not in the data.

\- Buying cost rates were checked on 19 December 2026 (gov.uk, Dubai Land Department and trustee fee guides). First-time buyer relief, legal, survey and mortgage costs are not included.

\- Past prices do not predict future returns. This is an analysis of registered sales, not financial advice.

