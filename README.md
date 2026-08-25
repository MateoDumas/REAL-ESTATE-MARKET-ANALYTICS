# Real Estate Market Analytics — Buenos Aires (CABA)

> **Datos sintéticos** — generados para simular el mercado inmobiliario porteño. **No son datos reales.** Proyecto profesional de Data Analytics end-to-end.

### Business Problem
Una inmobiliaria quiere entender:
- qué zonas son más caras
- cuánto cuesta el m²
- qué características se asocian a precios más altos
- qué tipos tienen mayor demanda
- cómo evolucionan los precios
- dónde hay oportunidades

---

## Estructura

```
.
├── data/
│   ├── raw/                # properties.csv, locations.csv, transactions.csv (sintéticos con problemas controlados)
│   ├── processed/          # properties_clean.csv + properties_with_outlier_flag.csv
│   └── properties_clean_reference.csv
├── src/
│   ├── data_cleaning.py    # normalización, duplicados, outliers, imputación
│   ├── data_quality_report.py
│   ├── metrics.py          # KPIs: Average/Median Price, Price/m², Days on Market, Growth
│   ├── eda.py              # EDA + correlaciones + limitaciones
│   └── visualizations.py   # Matplotlib/Seaborn/Plotly
├── reports/
│   ├── data_quality_report.md
│   ├── executive_report.md # Informe ejecutivo con separación datos/inferencias/recomendaciones
│   ├── metrics*.csv / correlation*.csv
│   └── figures/            # PNGs estáticos + HTML Plotly interactivos
├── dashboard/
│   └── app.py              # Streamlit Real Estate Market Dashboard
├── generate_data.py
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
```

Dashboard: http://localhost:8501 — KPIs (Average Price, Median Price, Price/m², Properties Sold, Avg Days on Market) + filtros (Neighborhood, Property Type, Price/Surface Range).

## KPIs (datos limpios, n=2.350)

| KPI | Valor |
|---|---|
| Average Price | US$ 282.628 |
| Median Price | US$ 235.000 |
| Price/m² median | US$ 2.030 |
| Properties Sold | 1.392 / 2.350 (59,2%) |
| Avg Days on Market | 87,8 (mediana 79) |
| Price Growth 2022-2024 | +5,4% (~2,6% anualizado) |

**Top price/m²:** Puerto Madero 3.680, Recoleta 3.019, Palermo 2.863 — **Value:** Mataderos 1.110, La Boca 1.141.

## Correlaciones (Pearson)

- surface_m2 ↔ price **r=0,80** (fuerte)
- rooms ↔ price r=0,69 (colineal con surface r=0,84)
- bathrooms ↔ price r=0,56
- age ↔ price r=-0,10 ; age ↔ price/m² r=-0,24
- parking ↔ price r≈0

> **Limitación:** correlación ≠ causalidad. Relaciones inyectadas en simulación; variables omitidas (amenities, piso, subte) no controladas.

## Data Quality (problemas controlados)

Nulls (bathrooms 4%, age 5%), duplicados (1,1% exactos + 57 por ID), formatos (`$ 235.000`, `55.7 m2`, `DD/MM/YYYY`), barrios inconsistentes (`palermo`, `Pto. Madero`), outliers (4%). Ver `reports/data_quality_report.md` — trazabilidad completa limpieza → imputación mediana por tipo, IQR 3×.

## Visualizaciones

- `01_distribution_price.png` — hist + KDE price & price/m²
- `02_box_price_neighborhood.png` / `03_box_ppm2_neighborhood.png`
- `04_box_price_property_type.png`
- `05_scatter_bivariate.png` + `05b_price_vs_surface_reg.png` + `05c_ppm2_vs_age.png`
- `06_correlation_matrix.png`
- `07_time_series.png` + `07_time_series_interactive.html`
- Plotly: `plotly_scatter_surface_price.html`, `plotly_box_price_neighborhood.html`, `plotly_bar_ppm2_neighborhood.html`

## Recomendaciones (resumen)

- **Buyers:** comprar por m², negociar antigüedad, evitar premium sin diferencial.
- **Sellers:** tasar por m² de barrio ±15%, DOM 79d mediana.
- **Agents:** segmentar Premium/Value/Equilibrio, alertas `price/m² > P75×1.35 & DOM>90d`, monitorear KPIs semanales.

Detallado en `reports/executive_report.md` con separación datos/análisis/inferencias/recomendaciones.

## Stack

Python, pandas, numpy, matplotlib, seaborn, plotly, scipy, scikit-learn, Streamlit.

## Licencia / Disclaimer

Uso educativo. Datos sintéticos — no representan el mercado real.
