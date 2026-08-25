"""
EDA + Correlaciones — Real Estate Market Analytics
Genera prints y guarda tablas en reports/
No asume causalidad: correlación ≠ causalidad.
"""
import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr
from pathlib import Path

CLEAN = Path("data/processed/properties_clean.csv")

def corr_with_p(df, col1, col2, method="pearson"):
    sub = df[[col1, col2]].dropna()
    if method=="pearson":
        r, p = pearsonr(sub[col1], sub[col2])
    else:
        r, p = spearmanr(sub[col1], sub[col2])
    return r, p, len(sub)

def main():
    df = pd.read_csv(CLEAN, parse_dates=["publication_date","sale_date"])
    print(f"[eda] n={len(df)}")

    # --- Distribuciones ---
    print("\n=== PRICE DISTRIBUTION ===")
    print(df["price_usd"].describe().to_string())
    print("\n=== PRICE_PER_M2 ===")
    print(df["price_per_m2"].describe().to_string())

    # --- Por barrio (price & ppm2) ---
    g = df.groupby("neighborhood")["price_usd"].agg(["count","mean","median","std"]).sort_values("median", ascending=False)
    print("\n=== Price by Neighborhood (median desc) ===")
    print(g.to_string())

    print("\n=== Price per m2 by Neighborhood ===")
    g2 = df.groupby("neighborhood")["price_per_m2"].agg(["count","mean","median","std"]).sort_values("median", ascending=False)
    print(g2.to_string())

    # --- Por tipo ---
    print("\n=== Price by Property Type ===")
    print(df.groupby("property_type")["price_usd"].agg(["count","mean","median","std"]).sort_values("median", ascending=False).to_string())
    print("\n=== Price per m2 by Property Type ===")
    print(df.groupby("property_type")["price_per_m2"].agg(["count","mean","median","std"]).to_string())

    # --- Bivariados ---
    for col in ["surface_m2","rooms","bathrooms","parking","age_years"]:
        # bucket vs price
        print(f"\n=== Price vs {col} (corr) ===")
        r_p, p_p, n = corr_with_p(df, col, "price_usd", "pearson")
        r_s, p_s, _ = corr_with_p(df, col, "price_usd", "spearman")
        print(f" Pearson  r={r_p:.3f} p={p_p:.2e} n={n}")
        print(f" Spearman r={r_s:.3f} p={p_s:.2e}")
        # also price_per_m2 vs col
        r2, p2, _ = corr_with_p(df, col, "price_per_m2", "pearson")
        print(f" vs price_per_m2 Pearson r={r2:.3f} p={p2:.2e}")

    # --- Correlación matriz principal ---
    cols = ["price_usd","price_per_m2","surface_m2","rooms","bathrooms","parking","age_years","days_on_market"]
    corr_pearson = df[cols].corr(method="pearson")
    corr_spearman = df[cols].corr(method="spearman")
    corr_pearson.to_csv("reports/correlation_pearson.csv", encoding="utf-8")
    corr_spearman.to_csv("reports/correlation_spearman.csv", encoding="utf-8")
    print("\n=== CORRELATION MATRIX (Pearson) ===")
    print(corr_pearson.round(3).to_string())
    print("\n[saved] reports/correlation_*.csv")

    # --- Evolución temporal ---
    df["pub_month"] = df["publication_date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("pub_month").agg(median_price=("price_usd","median"), median_ppm2=("price_per_m2","median"), count=("price_usd","count"))
    print("\n=== Price evolution (monthly median, last 12) ===")
    print(monthly.tail(12).to_string())

    # --- Demanda (count vendidos vs publicados) ---
    demand = df.groupby("neighborhood").agg(total=("price_usd","count"), sold=("is_sold","sum"))
    demand["sold_rate"] = (demand["sold"]/demand["total"]).round(3)
    demand = demand.sort_values("sold_rate", ascending=False)
    print("\n=== Demanda proxy (sold_rate por barrio) ===")
    print(demand.to_string())
    demand.to_csv("reports/demand_by_neighborhood.csv", encoding="utf-8")

    # --- Oportunidades: barrios con buen ppm2 y alta demanda ---
    opp = df.groupby("neighborhood").agg(median_ppm2=("price_per_m2","median"), sold_rate=("is_sold","mean"), count=("price_usd","count")).round(2)
    opp["value_score"] = (opp["sold_rate"]*100) / (opp["median_ppm2"]/1000)  # heurístico
    print("\n=== Oportunidad (value_score = sold_rate / ppm2) ===")
    print(opp.sort_values("value_score", ascending=False).to_string())

    # --- Guardar eda summary ---
    summary = {
        "n": len(df),
        "corr_surface_price_pearson": corr_pearson.loc["surface_m2","price_usd"],
        "corr_rooms_price": corr_pearson.loc["rooms","price_usd"],
        "corr_bathrooms_price": corr_pearson.loc["bathrooms","price_usd"],
        "corr_age_price": corr_pearson.loc["age_years","price_usd"],
        "corr_age_ppm2": corr_pearson.loc["age_years","price_per_m2"],
    }
    pd.Series(summary).to_csv("reports/eda_summary.csv", encoding="utf-8")
    print("\n[eda] summary:", summary)
    print("\n=== LIMITACIONES ===")
    print("- Correlación no implica causalidad; variables confundidoras (barrio, tipo, superficie) no controladas en bivariado.")
    print("- Datos sintéticos: relaciones generadas por simulación (superficie→precio, antigüedad→descuento). No generalizar a mercado real sin validación externa.")
    print("- Colinealidad: rooms ↔ surface (r~0.7) infla correlaciones individuales con precio.")
    print("- Outliers removidos (4%); resultados sensibles a umbral IQR 3×.")

if __name__ == "__main__":
    main()
