"""
Real Estate Market Dashboard — Streamlit + Plotly
Datos sintéticos (Buenos Aires) — No son datos reales
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Real Estate Market Analytics — CABA", layout="wide", page_icon="🏠")

CLEAN = Path("data/processed/properties_clean.csv")
# Load
@st.cache_data
def load_data():
    df = pd.read_csv(CLEAN, parse_dates=["publication_date","sale_date"])
    df["pub_year"] = df["publication_date"].dt.year
    df["pub_month"] = df["publication_date"].dt.to_period("M").dt.to_timestamp()
    return df

df = load_data()

st.title("🏠 Real Estate Market Analytics — Buenos Aires (CABA)")
st.caption("Datos **sintéticos** generados para simular el mercado porteño. No son datos reales. Proyecto profesional de Data Analytics.")

# Sidebar filters
st.sidebar.header("🔎 Filtros")
all_nbh = sorted(df["neighborhood"].unique().tolist())
sel_nbh = st.sidebar.multiselect("Barrio (Neighborhood)", all_nbh, default=all_nbh)
all_types = sorted(df["property_type"].unique().tolist())
sel_types = st.sidebar.multiselect("Tipo de Propiedad", all_types, default=all_types)

price_min, price_max = int(df["price_usd"].min()), int(df["price_usd"].max())
sel_price = st.sidebar.slider("Rango de Precio (USD)", price_min, price_max, (price_min, price_max), step=5000, format="$%d")
surf_min, surf_max = int(df["surface_m2"].min()), int(df["surface_m2"].max())
sel_surf = st.sidebar.slider("Rango de Superficie (m²)", surf_min, surf_max, (surf_min, surf_max))

year_min, year_max = int(df["pub_year"].min()), int(df["pub_year"].max())
sel_year = st.sidebar.slider("Año de publicación", year_min, year_max, (year_min, year_max))

# Apply
fdf = df[
    (df["neighborhood"].isin(sel_nbh)) &
    (df["property_type"].isin(sel_types)) &
    (df["price_usd"].between(sel_price[0], sel_price[1])) &
    (df["surface_m2"].between(sel_surf[0], sel_surf[1])) &
    (df["pub_year"].between(sel_year[0], sel_year[1]))
]

if len(fdf)==0:
    st.warning("No hay datos con los filtros seleccionados. Ajustá los rangos.")
    st.stop()

# KPIs
k1,k2,k3,k4,k5 = st.columns(5)
with k1:
    st.metric("Average Price", f"US$ {fdf['price_usd'].mean():,.0f}")
with k2:
    st.metric("Median Price", f"US$ {fdf['price_usd'].median():,.0f}")
with k3:
    st.metric("Price / m² (median)", f"US$ {fdf['price_per_m2'].median():,.0f}")
with k4:
    st.metric("Properties Sold", f"{fdf['is_sold'].sum()} / {len(fdf)} ({fdf['is_sold'].mean()*100:.1f}%)")
with k5:
    avg_dom = fdf.loc[fdf["is_sold"], "days_on_market"].mean()
    st.metric("Avg Days on Market", f"{avg_dom:.0f} días" if pd.notna(avg_dom) else "—")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Precios por Barrio", "🏘️ Por Tipo & Superficie", "📈 Evolución Temporal", "🔗 Correlaciones", "📋 Tabla & Oportunidades"])

with tab1:
    c1,c2 = st.columns(2)
    with c1:
        g = fdf.groupby("neighborhood")["price_usd"].median().sort_values(ascending=False).reset_index()
        fig = px.bar(g, x="neighborhood", y="price_usd", color="price_usd", color_continuous_scale="Viridis", title="Precio Mediano por Barrio")
        fig.update_layout(showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        g2 = fdf.groupby("neighborhood")["price_per_m2"].median().sort_values(ascending=False).reset_index()
        fig2 = px.bar(g2, x="neighborhood", y="price_per_m2", color="price_per_m2", color_continuous_scale="Plasma", title="Precio por m² Mediano por Barrio")
        fig2.update_layout(showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(fig2, use_container_width=True)
    # Box
    fig_box = px.box(fdf, x="neighborhood", y="price_usd", color="neighborhood", title="Distribución de Precios por Barrio (Box)")
    fig_box.update_layout(showlegend=False, xaxis_tickangle=-30)
    st.plotly_chart(fig_box, use_container_width=True)
    # Insight
    top_ppm = g2.iloc[0]
    low_ppm = g2.iloc[-1]
    st.info(f"**Insight (datos filtrados):** Barrio más caro por m²: **{top_ppm['neighborhood']}** (US$ {top_ppm['price_per_m2']:,.0f}/m²). Más accesible: **{low_ppm['neighborhood']}** (US$ {low_ppm['price_per_m2']:,.0f}/m²). Gap {(top_ppm['price_per_m2']/low_ppm['price_per_m2']-1)*100:.0f}%.")

with tab2:
    c1,c2 = st.columns(2)
    with c1:
        g = fdf.groupby("property_type")["price_usd"].median().sort_values(ascending=False).reset_index()
        fig = px.bar(g, x="property_type", y="price_usd", color="property_type", title="Precio Mediano por Tipo")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.box(fdf, x="property_type", y="price_per_m2", color="property_type", title="Price/m² por Tipo")
        st.plotly_chart(fig, use_container_width=True)
    # Scatter
    fig_sc = px.scatter(fdf, x="surface_m2", y="price_usd", color="neighborhood", size="rooms", hover_data=["property_type","price_per_m2","age_years","days_on_market"], title="Precio vs Superficie (burbuja = ambientes)", opacity=0.65)
    st.plotly_chart(fig_sc, use_container_width=True)
    fig_sc2 = px.scatter(fdf, x="age_years", y="price_per_m2", color="property_type", trendline="ols", title="Price/m² vs Antigüedad (tendencia negativa)", opacity=0.6)
    st.plotly_chart(fig_sc2, use_container_width=True)
    st.caption("Nota: la regresión OLS es descriptiva. No implica causalidad. Superficie y barrio son confundidores.")

with tab3:
    monthly = fdf.groupby("pub_month").agg(median_price=("price_usd","median"), median_ppm2=("price_per_m2","median"), count=("price_usd","count"), avg_dom=("days_on_market","mean")).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["pub_month"], y=monthly["median_price"], mode="lines+markers", name="Median Price", line=dict(color="#5B6ABF", width=3)))
    fig.add_trace(go.Scatter(x=monthly["pub_month"], y=monthly["median_ppm2"], mode="lines+markers", name="Median Price/m²", yaxis="y2", line=dict(color="#2CA58D", width=3, dash="dot")))
    fig.update_layout(title="Evolución Mensual — Precio y Precio/m²", xaxis_title="Mes", yaxis_title="Median Price USD", yaxis2=dict(title="USD/m²", overlaying="y", side="right"), hovermode="x unified", template="plotly_white", legend=dict(orientation="h", y=1.05))
    st.plotly_chart(fig, use_container_width=True)
    c1,c2 = st.columns(2)
    with c1:
        fig_c = px.bar(monthly, x="pub_month", y="count", title="Volumen publicado por mes")
        st.plotly_chart(fig_c, use_container_width=True)
    with c2:
        fig_d = px.line(monthly, x="pub_month", y="avg_dom", markers=True, title="Avg Days on Market (vendidas) por mes de publicación")
        st.plotly_chart(fig_d, use_container_width=True)
    # Price growth KPI
    if monthly["median_price"].iloc[0]>0:
        growth = (monthly["median_price"].iloc[-1]/monthly["median_price"].iloc[0]-1)*100
        st.metric("Crecimiento mediano (primer vs último mes visible)", f"{growth:+.1f}%")

with tab4:
    corr_cols = ["price_usd","price_per_m2","surface_m2","rooms","bathrooms","parking","age_years","days_on_market"]
    corr = fdf[corr_cols].corr(numeric_only=True)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Matriz de Correlación (Pearson) — filtrada")
    st.plotly_chart(fig, use_container_width=True)
    # Bivariate table
    # Compute spearman too
    st.subheader("Correlaciones clave (datos filtrados)")
    def r(col): 
        a = fdf[col].corr(fdf["price_usd"])
        b = fdf[col].corr(fdf["price_per_m2"])
        return a,b
    for col in ["surface_m2","rooms","bathrooms","age_years"]:
        a,b = r(col)
        st.write(f"**{col}** — corr con `price_usd`: `{a:.3f}` | con `price_per_m2`: `{b:.3f}`")
    st.warning("**Limitaciones:** Correlación ≠ causalidad. ‘rooms’ y ‘surface_m2’ están colineales (r≈0.84). El efecto de ‘age’ sobre precio está mediado por barrio/tipo. Datos sintéticos: relaciones inyectadas (precio~superficie, descuento por antigüedad).")

with tab5:
    # Oportunidades score
    opp = fdf.groupby("neighborhood").agg(median_ppm2=("price_per_m2","median"), sold_rate=("is_sold","mean"), count=("price_usd","count"), median_price=("price_usd","median")).round(2).reset_index()
    opp["value_score"] = (opp["sold_rate"]*100) / (opp["median_ppm2"]/1000)
    opp = opp.sort_values("value_score", ascending=False)
    st.subheader("Oportunidades por barrio (heurístico)")
    st.dataframe(opp.style.format({"median_ppm2":"{:.0f}","sold_rate":"{:.2%}","value_score":"{:.1f}","median_price":"${:,.0f}"}), use_container_width=True)
    st.caption("value_score = (sold_rate ×100) / (median_ppm2/1000). Alto = alta demanda relativa a precio/m². Es descriptivo, no recomendación de inversión.")
    # Tabla filtrada
    st.subheader("Propiedades (muestra)")
    show_cols = ["property_id","property_type","neighborhood","price_usd","surface_m2","price_per_m2","rooms","bathrooms","parking","age_years","publication_date","sale_date","days_on_market","is_sold"]
    st.dataframe(fdf[show_cols].head(500), use_container_width=True, height=400)
    csv = fdf[show_cols].to_csv(index=False).encode("utf-8")
    st.download_button("📥 Descargar CSV filtrado", csv, file_name="properties_filtered.csv", mime="text/csv")

st.sidebar.divider()
st.sidebar.info("**Separación conceptual:**\n- *Datos*: CSVs sintéticos\n- *Análisis*: métricas/EDA/visualizaciones\n- *Inferencias*: correlaciones & patrones (no causales)\n- *Recomendaciones*: ver Informe Ejecutivo")
if st.sidebar.button("📄 Abrir Informe Ejecutivo"):
    st.sidebar.write("Ver `reports/executive_report.md` en el repo.")
