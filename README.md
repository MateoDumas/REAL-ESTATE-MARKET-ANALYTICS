# Real Estate Market Analytics — Buenos Aires (CABA)

> **Synthetic data** — generated to simulate the Buenos Aires real estate market. **Not real market data.** Professional end-to-end Data Analytics project.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75)
![License](https://img.shields.io/badge/Data-Synthetic-lightgrey)

![Real estate dashboard with filters, KPIs and prices by neighborhood](docs/dashboard.png)

### Business Problem
A real estate agency wants to understand:
- which neighborhoods are most expensive
- price per m²
- which features are associated with higher prices
- which property types have the highest demand
- how prices evolve over time
- where market opportunities exist

**What this answers:** *"What does the data tell us about the real estate market?"* — with a clear separation between **data / analysis / inferences / recommendations**.

---

## Structure

```
.
├── data/
│   ├── raw/                # properties.csv, locations.csv, transactions.csv (synthetic with controlled quality issues)
│   ├── processed/          # properties_clean.csv + properties_with_outlier_flag.csv
│   └── properties_clean_reference.csv
├── src/
│   ├── data_cleaning.py        # normalization, duplicates, outliers (IQR 3×), imputation
│   ├── data_quality_report.py  # data quality audit before/after
│   ├── metrics.py              # KPIs: Average/Median Price, Price/m², Days on Market, Growth
│   ├── eda.py                  # EDA + correlations + limitations
│   └── visualizations.py       # Matplotlib / Seaborn / Plotly
├── reports/
│   ├── data_quality_report.md
│   ├── executive_report.md     # Executive report (data → inferences → recommendations for Buyers/Sellers/Agents)
│   ├── metrics*.csv / correlation*.csv
│   └── figures/                # static PNGs + interactive Plotly HTML
├── dashboard/
│   └── app.py                  # Streamlit Real Estate Market Dashboard
├── generate_data.py            # synthetic data generator (seed 42, Buenos Aires)
└── requirements.txt
```

## Quickstart

```bash
pip install -r requirements.txt

python generate_data.py
python src/data_cleaning.py
python src/data_quality_report.py
python src/metrics.py
python src/eda.py
python src/visualizations.py

streamlit run dashboard/app.py
# -> http://localhost:8501
```

Dashboard KPIs: **Average Price, Median Price, Price/m², Properties Sold, Avg Days on Market** · Filters: **Neighborhood, Property Type, Price Range, Surface Range**.

## KPIs (clean data, n=2,350)

| KPI | Value |
|---|---|
| Average Price | US$ 282,628 |
| Median Price | US$ 235,000 |
| Median Price/m² | US$ 2,030 |
| Properties Sold | 1,392 / 2,350 (59.2%) |
| Avg Days on Market | 87.8 (median 79) |
| Price Growth 2022–2024 | +5.4% (~2.6% annualized) |

**Top price/m²:** Puerto Madero 3,680 · Recoleta 3,019 · Palermo 2,863 — **Value:** Mataderos 1,110 · La Boca 1,141

## Correlations (Pearson, n=2,350)

- `surface_m2 ↔ price` **r=0.80** (strong)
- `rooms ↔ price` r=0.69 (collinear with surface r=0.84)
- `bathrooms ↔ price` r=0.56
- `age ↔ price` r=-0.10 ; `age ↔ price/m²` r=-0.24
- `parking ↔ price` r≈0.00

> **Limitation:** correlation ≠ causation. Relationships are injected by simulation; omitted variables (floor, amenities quant, subway distance) not controlled.

## Data Quality (controlled issues)

Nulls (bathrooms 4%, age 5%), exact duplicates 1.1% + 57 by ID, formats (`$ 235.000`, `55.7 m2`, `DD/MM/YYYY`), inconsistent neighborhoods (`palermo`, `Pto. Madero`), outliers 4% (IQR 3×). Full audit: `reports/data_quality_report.md` — imputation by type median, flag preservation in `properties_with_outlier_flag.csv`.

## Visualizations

- `01_distribution_price.png` — hist + KDE price & price/m²
- `02_box_price_neighborhood.png` / `03_box_ppm2_neighborhood.png`
- `04_box_price_property_type.png`
- `05_scatter_bivariate.png` + `05b_price_vs_surface_reg.png` (r=0.80) + `05c_ppm2_vs_age.png` (r=-0.24)
- `06_correlation_matrix.png`
- `07_time_series.png` + interactive `07_time_series_interactive.html`
- Plotly: `plotly_scatter_surface_price.html`, `plotly_box_price_neighborhood.html`, `plotly_bar_ppm2_neighborhood.html`

## Recommendations (summary)

- **Buyers:** compare by m², negotiate age discount, avoid premium without differential.
- **Sellers:** price by neighborhood m² ±15%, median DOM 79d.
- **Agents:** segment Premium/Value/Balanced, alert `price/m² > P75×1.35 & DOM>90d`, weekly KPI monitoring.

Full detail with separation data/analysis/inferences/recommendations: `reports/executive_report.md`.

## Stack

**Python** · pandas · numpy · matplotlib · seaborn · plotly · scipy · scikit-learn · Streamlit

## Disclaimer

For educational purposes only. Synthetic data — does not represent the real market.
