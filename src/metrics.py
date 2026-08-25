"""
Cálculo de KPIs — Real Estate Market Analytics
Fuente: data/processed/properties_clean.csv
Genera: reports/metrics.csv y consola + métricas por segmento
"""
import pandas as pd
import numpy as np
from pathlib import Path

CLEAN = Path("data/processed/properties_clean.csv")
OUT_METRICS = Path("reports/metrics.csv")
OUT_BY_NBH = Path("reports/metrics_by_neighborhood.csv")
OUT_BY_TYPE = Path("reports/metrics_by_property_type.csv")

def main():
    df = pd.read_csv(CLEAN, parse_dates=["publication_date","sale_date"])
    print(f"[metrics] rows: {len(df)}")
    # --- KPIs globales ---
    kpis = {}
    kpis["total_properties"] = len(df)
    kpis["properties_sold"] = int(df["is_sold"].sum())
    kpis["sell_through_rate_pct"] = round(df["is_sold"].mean()*100,2)
    kpis["average_price_usd"] = round(df["price_usd"].mean(),0)
    kpis["median_price_usd"] = round(df["price_usd"].median(),0)
    kpis["price_p25"] = round(df["price_usd"].quantile(0.25),0)
    kpis["price_p75"] = round(df["price_usd"].quantile(0.75),0)
    kpis["price_std"] = round(df["price_usd"].std(),0)
    kpis["average_price_per_m2"] = round(df["price_per_m2"].mean(),2)
    kpis["median_price_per_m2"] = round(df["price_per_m2"].median(),2)
    kpis["average_surface_m2"] = round(df["surface_m2"].mean(),2)
    kpis["median_surface_m2"] = round(df["surface_m2"].median(),2)
    kpis["average_days_on_market"] = round(df.loc[df["is_sold"], "days_on_market"].mean(),1)
    kpis["median_days_on_market"] = round(df.loc[df["is_sold"], "days_on_market"].median(),1)
    # Price growth: comparar precio mediano por año de publicación (2022 vs 2024) — sintético con leve apreciación
    df["pub_year"] = df["publication_date"].dt.year
    yearly = df.groupby("pub_year")["price_usd"].median()
    if 2022 in yearly.index and 2024 in yearly.index:
        kpis["price_growth_2022_2024_pct"] = round((yearly.loc[2024]/yearly.loc[2022]-1)*100,2)
        kpis["price_growth_annualized_pct"] = round(((yearly.loc[2024]/yearly.loc[2022])**(1/2)-1)*100,2)
    else:
        kpis["price_growth_2022_2024_pct"] = np.nan
    # Price per m2 growth
    yearly_ppm2 = df.groupby("pub_year")["price_per_m2"].median()
    if 2022 in yearly_ppm2.index and 2024 in yearly_ppm2.index:
        kpis["ppm2_growth_2022_2024_pct"] = round((yearly_ppm2.loc[2024]/yearly_ppm2.loc[2022]-1)*100,2)
    # Mostrar
    print("\n=== KPIs GLOBALES ===")
    for k,v in kpis.items():
        print(f"{k:30s} {v}")

    # Guardar
    pd.DataFrame([kpis]).T.reset_index().rename(columns={"index":"metric",0:"value"}).to_csv(OUT_METRICS, index=False, encoding="utf-8")
    print(f"\n[ok] KPIs guardados en {OUT_METRICS}")

    # --- Por barrio ---
    by_nbh = df.groupby("neighborhood").agg(
        count=("price_usd","count"),
        avg_price=("price_usd","mean"),
        median_price=("price_usd","median"),
        avg_price_per_m2=("price_per_m2","mean"),
        median_price_per_m2=("price_per_m2","median"),
        avg_surface=("surface_m2","mean"),
        median_dom=("days_on_market","median"),
        sold_rate=("is_sold","mean"),
    ).round(2).sort_values("avg_price", ascending=False)
    by_nbh["sold_rate_pct"] = (by_nbh["sold_rate"]*100).round(2)
    by_nbh.to_csv(OUT_BY_NBH, encoding="utf-8")
    print(f"\n=== Top 5 barrios por precio ===")
    print(by_nbh.head(7).to_string())
    print(f"[ok] Métricas por barrio -> {OUT_BY_NBH}")

    # --- Por tipo de propiedad ---
    by_type = df.groupby("property_type").agg(
        count=("price_usd","count"),
        avg_price=("price_usd","mean"),
        median_price=("price_usd","median"),
        avg_price_per_m2=("price_per_m2","mean"),
        median_price_per_m2=("price_per_m2","median"),
        avg_surface=("surface_m2","mean"),
        avg_dom=("days_on_market","mean"),
        sold_rate=("is_sold","mean"),
    ).round(2).sort_values("avg_price", ascending=False)
    by_type["sold_rate_pct"] = (by_type["sold_rate"]*100).round(2)
    by_type.to_csv(OUT_BY_TYPE, encoding="utf-8")
    print(f"\n=== Por tipo de propiedad ===")
    print(by_type.to_string())
    print(f"[ok] Métricas por tipo -> {OUT_BY_TYPE}")

    # --- Price evolution time series (monthly) ---
    df["pub_month"] = df["publication_date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("pub_month").agg(median_price=("price_usd","median"), median_ppm2=("price_per_m2","median"), count=("price_usd","count")).reset_index()
    monthly.to_csv("reports/price_evolution_monthly.csv", index=False, encoding="utf-8")
    print(f"[ok] Evolución mensual -> reports/price_evolution_monthly.csv")
    print(monthly.tail(6).to_string(index=False))

if __name__ == "__main__":
    main()
