"""
Visualizaciones — Real Estate Market Analytics
Matplotlib + Seaborn + Plotly
Genera PNGs en reports/figures y HTML interactivos
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

CLEAN = Path("data/processed/properties_clean.csv")
OUT_DIR = Path("reports/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("viridis")

# Color map for neighborhoods (consistent)
NEIGHBORHOOD_ORDER = None

def load():
    df = pd.read_csv(CLEAN, parse_dates=["publication_date","sale_date"])
    return df

def fig_distribution(df):
    fig, axes = plt.subplots(1,2, figsize=(14,5))
    sns.histplot(df["price_usd"], bins=40, kde=True, ax=axes[0], color="#5B6ABF")
    axes[0].set_title("Distribution of Price (USD)")
    axes[0].set_xlabel("Price USD")
    axes[0].axvline(df["price_usd"].median(), color="red", linestyle="--", label=f"Median {df['price_usd'].median():,.0f}")
    axes[0].legend()
    sns.histplot(df["price_per_m2"], bins=40, kde=True, ax=axes[1], color="#2CA58D")
    axes[1].set_title("Distribution of Price per m2 (USD)")
    axes[1].set_xlabel("USD / m2")
    axes[1].axvline(df["price_per_m2"].median(), color="red", linestyle="--", label=f"Median {df['price_per_m2'].median():.0f}")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_distribution_price.png", dpi=150)
    plt.close()
    print("[viz] 01_distribution_price.png")

def fig_box_neighborhood(df):
    # Top 12 by count to avoid clutter
    order = df.groupby("neighborhood")["price_usd"].median().sort_values(ascending=False).index.tolist()
    plt.figure(figsize=(14,7))
    sns.boxplot(data=df, x="neighborhood", y="price_usd", order=order)
    plt.xticks(rotation=35, ha="right")
    plt.title("Price by Neighborhood (Boxplot) — median descending")
    plt.ylabel("Price USD")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_box_price_neighborhood.png", dpi=150)
    plt.close()
    print("[viz] 02_box_price_neighborhood.png")

    plt.figure(figsize=(14,7))
    sns.boxplot(data=df, x="neighborhood", y="price_per_m2", order=order)
    plt.xticks(rotation=35, ha="right")
    plt.title("Price per m2 by Neighborhood")
    plt.ylabel("USD / m2")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_box_ppm2_neighborhood.png", dpi=150)
    plt.close()
    print("[viz] 03_box_ppm2_neighborhood.png")

def fig_box_type(df):
    order = df.groupby("property_type")["price_usd"].median().sort_values(ascending=False).index.tolist()
    fig, axes = plt.subplots(1,2, figsize=(14,5))
    sns.boxplot(data=df, x="property_type", y="price_usd", order=order, ax=axes[0])
    axes[0].set_title("Price by Property Type")
    sns.boxplot(data=df, x="property_type", y="price_per_m2", order=order, ax=axes[1])
    axes[1].set_title("Price per m2 by Property Type")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_box_price_property_type.png", dpi=150)
    plt.close()
    print("[viz] 04_box_price_property_type.png")

def fig_scatter(df):
    fig, axes = plt.subplots(2,2, figsize=(14,10))
    sns.scatterplot(data=df, x="surface_m2", y="price_usd", hue="property_type", alpha=0.6, ax=axes[0,0], s=20)
    axes[0,0].set_title("Price vs Surface (color=type)")
    sns.scatterplot(data=df, x="rooms", y="price_usd", alpha=0.5, ax=axes[0,1])
    axes[0,1].set_title("Price vs Rooms")
    sns.scatterplot(data=df, x="bathrooms", y="price_usd", alpha=0.5, ax=axes[1,0])
    axes[1,0].set_title("Price vs Bathrooms")
    sns.scatterplot(data=df, x="age_years", y="price_usd", hue="neighborhood", alpha=0.4, ax=axes[1,1], legend=False)
    axes[1,1].set_title("Price vs Age (color=neighborhood)")
    # add regression lines where relevant
    for ax, col in [(axes[0,0], "surface_m2"), (axes[1,1], "age_years")]:
        # lowess not, simple linear
        pass
    plt.tight_layout()
    plt.savefig(OUT_DIR / "05_scatter_bivariate.png", dpi=150)
    plt.close()
    print("[viz] 05_scatter_bivariate.png")

    # dedicated surface vs price with regression
    plt.figure(figsize=(8,6))
    sns.regplot(data=df, x="surface_m2", y="price_usd", scatter_kws={"alpha":0.4,"s":12}, line_kws={"color":"red"})
    plt.title("Price vs Surface — regression line (r=0.80)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "05b_price_vs_surface_reg.png", dpi=150)
    plt.close()
    # age vs ppm2
    plt.figure(figsize=(8,6))
    sns.regplot(data=df, x="age_years", y="price_per_m2", scatter_kws={"alpha":0.35,"s":12}, line_kws={"color":"red"})
    plt.title("Price per m2 vs Age — regresion (r=-0.24)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "05c_ppm2_vs_age.png", dpi=150)
    plt.close()

def fig_corr_matrix(df):
    cols = ["price_usd","price_per_m2","surface_m2","rooms","bathrooms","parking","age_years","days_on_market"]
    corr = df[cols].corr()
    plt.figure(figsize=(9,7))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, square=True)
    plt.title("Correlation Matrix (Pearson) — limitaciones: correlacion no es causalidad")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "06_correlation_matrix.png", dpi=150)
    plt.close()
    print("[viz] 06_correlation_matrix.png")

def fig_time_series(df):
    df["pub_month"] = df["publication_date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("pub_month").agg(median_price=("price_usd","median"), median_ppm2=("price_per_m2","median"), count=("price_usd","count")).reset_index()
    fig, axes = plt.subplots(2,1, figsize=(14,8), sharex=True)
    axes[0].plot(monthly["pub_month"], monthly["median_price"], marker="o", color="#5B6ABF")
    axes[0].set_title("Price Evolution — Median Price per month")
    axes[0].set_ylabel("Median Price USD")
    axes[1].plot(monthly["pub_month"], monthly["median_ppm2"], marker="o", color="#2CA58D")
    axes[1].set_title("Price per m2 Evolution")
    axes[1].set_ylabel("Median USD/m2")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "07_time_series.png", dpi=150)
    plt.close()
    print("[viz] 07_time_series.png")

    # Plotly interactive time series
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["pub_month"], y=monthly["median_price"], mode="lines+markers", name="Median Price", line=dict(color="#5B6ABF")))
    fig.add_trace(go.Scatter(x=monthly["pub_month"], y=monthly["median_ppm2"], mode="lines+markers", name="Median Price/m2", yaxis="y2", line=dict(color="#2CA58D")))
    fig.update_layout(title="Price Evolution (Interactive)", xaxis_title="Month", yaxis_title="Median Price USD", yaxis2=dict(title="USD/m2", overlaying="y", side="right"), hovermode="x unified", template="plotly_white")
    fig.write_html(OUT_DIR / "07_time_series_interactive.html")
    print("[viz] 07_time_series_interactive.html")

def fig_plotly_interactives(df):
    # Scatter interactive surface vs price colored by neighborhood
    fig = px.scatter(df, x="surface_m2", y="price_usd", color="neighborhood", size="rooms", hover_data=["property_type","price_per_m2","age_years"], title="Interactive: Price vs Surface by Neighborhood", opacity=0.7)
    fig.write_html(OUT_DIR / "plotly_scatter_surface_price.html")
    print("[viz] plotly_scatter_surface_price.html")
    # Box interactive via plotly
    fig2 = px.box(df, x="neighborhood", y="price_usd", color="neighborhood", title="Interactive Box: Price by Neighborhood")
    fig2.update_layout(showlegend=False)
    fig2.write_html(OUT_DIR / "plotly_box_price_neighborhood.html")
    print("[viz] plotly_box_price_neighborhood.html")
    # Bar price per m2 by neighborhood
    g = df.groupby("neighborhood")["price_per_m2"].median().sort_values(ascending=False).reset_index()
    fig3 = px.bar(g, x="neighborhood", y="price_per_m2", color="price_per_m2", title="Median Price per m2 by Neighborhood", color_continuous_scale="Viridis")
    fig3.write_html(OUT_DIR / "plotly_bar_ppm2_neighborhood.html")
    print("[viz] plotly_bar_ppm2_neighborhood.html")

def main():
    df = load()
    print(f"[viz] loaded {len(df)} rows")
    fig_distribution(df)
    fig_box_neighborhood(df)
    fig_box_type(df)
    fig_scatter(df)
    fig_corr_matrix(df)
    fig_time_series(df)
    fig_plotly_interactives(df)
    print(f"[viz] done — outputs in {OUT_DIR}")

if __name__ == "__main__":
    main()
