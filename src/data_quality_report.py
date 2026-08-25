"""
Data Quality Report — análisis de calidad sobre data/raw (antes de limpieza)
y validación sobre data/processed (después).

Genera: reports/data_quality_report.md + consola
"""
import pandas as pd
import numpy as np
from pathlib import Path

RAW = Path("data/raw/properties.csv")
CLEAN = Path("data/processed/properties_clean.csv")
FLAG = Path("data/processed/properties_with_outlier_flag.csv")
OUT_MD = Path("reports/data_quality_report.md")

def report():
    raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, encoding="utf-8")
    # para nulls, empty string = null
    # Conteo real de nulls por columna (vacío o "nan")
    def is_null(s):
        return (s=="") | (s.str.lower()=="nan") | (s=="NaN")
    lines = []
    lines.append("# Data Quality Report — Real Estate Market Analytics\n")
    lines.append("> **Datos sintéticos** — generados para simular Buenos Aires. No son datos reales.\n")
    lines.append(f"**Fecha:** 2025-06-30  | **Raw shape:** {raw.shape}  | **Columnas:** {list(raw.columns)}\n")
    lines.append("---\n")
    lines.append("## 1. Resumen de problemas controlados (inyectados)\n")
    lines.append("| Problema | Frecuencia esperada | Observado | Detalle |\n|---|---|---|---|\n")
    # nulls
    null_counts = {c: is_null(raw[c]).sum() for c in raw.columns}
    total = len(raw)
    for c in ["bathrooms","parking","age_years","amenities","price_usd","surface_m2"]:
        cnt = null_counts[c]
        lines.append(f"| Nulls `{c}` | 3-6% | {cnt} ({cnt/total*100:.2f}%) | Vacío/NaN |\n")
    # duplicates
    dup_exact = raw.duplicated().sum()
    dup_pid = raw.duplicated(subset=["property_id"]).sum()
    lines.append(f"| Duplicados exactos | ~1.5% | {dup_exact} ({dup_exact/total*100:.2f}%) | Fila idéntica |\n")
    lines.append(f"| Duplicados por `property_id` | ~0.8% | {dup_pid} | Mismo ID precio levemente distinto |\n")
    # formatos incorrectos
    price_dollar = raw["price_usd"].str.contains("$", regex=False).sum()
    lines.append(f"| `price_usd` formato `\"$ 235.000\"` | ~3% | {price_dollar} ({price_dollar/total*100:.2f}%) | Miles con punto |\n")
    surf_m2 = raw["surface_m2"].str.contains("m2", regex=False).sum()
    lines.append(f"| `surface_m2` sufijo `\"m2\"` | ~2% | {surf_m2} ({surf_m2/total*100:.2f}%) | \"55.7 m2\" |\n")
    pub_slash = raw["publication_date"].str.contains("/", regex=False).sum()
    sale_slash = raw["sale_date"].str.contains("/", regex=False).sum()
    lines.append(f"| Fechas `DD/MM/YYYY` | ~4% | pub {pub_slash} sale {sale_slash} | Mix ISO + DD/MM/YYYY |\n")
    # inconsistencias de barrio
    # contar variantes no canónicas
    canonical = ["Palermo","Recoleta","Puerto Madero","Belgrano","Núñez","Caballito","Villa Urquiza","Almagro","Villa Crespo","San Telmo","Barracas","La Boca","Flores","Mataderos","Liniers","Saavedra","Coghlan","Colegiales","Chacarita","Boedo"]
    non_canon = (~raw["neighborhood"].isin(canonical)).sum()
    lines.append(f"| `neighborhood` inconsistente | ~5% | {non_canon} ({non_canon/total*100:.2f}%) | Ej: \"palermo\", \"Pto. Madero\", \"V. Urquiza\" |\n")
    loc_non = (~raw["location"].isin(["CABA"])).sum()
    lines.append(f"| `location` inconsistente | ~3% | {loc_non} ({loc_non/total*100:.2f}%) | \"Capital Federal\", \"caba\" |\n")
    amen_semi = raw["amenities"].str.contains(";", regex=False).sum()
    lines.append(f"| `amenities` separador `;` | ~4% | {amen_semi} | \";\" en lugar de \",\" |\n")
    lines.append("\n---\n")
    lines.append("## 2. Profiling crudo (raw)\n")
    # null table
    lines.append("### Nulls por columna\n")
    lines.append("| Columna | Nulls | % |\n|---|---|---|\n")
    for c in raw.columns:
        cnt = is_null(raw[c]).sum()
        if cnt>0:
            lines.append(f"| {c} | {cnt} | {cnt/total*100:.2f}% |\n")
    # duplicates
    lines.append("\n### Duplicados\n")
    lines.append(f"- Filas duplicadas exactas: **{dup_exact}**\n")
    lines.append(f"- `property_id` duplicados: **{dup_pid}**\n")
    # outliers crudos
    # intentar parse numérico rápido para describir
    def try_price(x):
        if x=="" or str(x).lower()=="nan": return np.nan
        s=str(x).strip()
        if "$" in s:
            s=s.replace("$","").replace(".","").replace(",","").strip()
            try: return float(s)
            except: return np.nan
        else:
            s=s.replace(",","").strip()
            try: return float(s)
            except: return np.nan
    prices = raw["price_usd"].apply(try_price)
    def try_surface(x):
        if x=="" or str(x).lower()=="nan": return np.nan
        s=str(x).strip().lower().replace("m2","").replace("m²","").strip().replace(",",".")
        try: return float(s)
        except: return np.nan
    surfaces = raw["surface_m2"].apply(try_surface)
    lines.append("\n### Outliers (estimado sobre raw parseado)\n")
    lines.append(f"- price_usd: min {prices.min():,.0f} — Q1 {prices.quantile(0.25):,.0f} — median {prices.median():,.0f} — Q3 {prices.quantile(0.75):,.0f} — max {prices.max():,.0f}\n")
    lines.append(f"- surface_m2: min {surfaces.min():.1f} — median {surfaces.median():.1f} — max {surfaces.max():.1f}\n")
    # formatos
    lines.append("\n### Formatos detectados (ejemplos)\n")
    ex_price = raw[raw["price_usd"].str.contains("$", regex=False)]["price_usd"].head(3).tolist()
    lines.append(f"- `price_usd` con $: {ex_price}\n")
    ex_surf = raw[raw["surface_m2"].str.contains("m2", regex=False)]["surface_m2"].head(3).tolist()
    lines.append(f"- `surface_m2` con m2: {ex_surf}\n")
    ex_nbh = raw[~raw["neighborhood"].isin(canonical)]["neighborhood"].value_counts().head(5).to_dict()
    lines.append(f"- `neighborhood` variantes: {ex_nbh}\n")
    lines.append("\n---\n")
    lines.append("## 3. Acciones de limpieza (src/data_cleaning.py)\n")
    lines.append("1. **Parseo de moneda/superficie**: `$ 235.000` → `235000`; `\"55.7 m2\"` → `55.7`\n")
    lines.append("2. **Normalización categórica**: `neighborhood` mapeado a 20 valores canónicos; `location` → `CABA`\n")
    lines.append("3. **Fechas**: `pd.to_datetime(dayfirst=True)` + `errors='coerce'` para ISO y DD/MM/YYYY\n")
    lines.append("4. **Amenities**: separadores `;` → `,` y deduplicación\n")
    lines.append("5. **Duplicados**: `drop_duplicates` exactos (35) + `property_id` (22) — se conserva la primera publicación\n")
    lines.append("6. **Outliers**: flag por IQR 3× en `price_usd`, `surface_m2`, `price_per_m2` + hard caps (price>1.5M o surface>500) → 101 flaggeados (4.04%), removidos del dataset limpio\n")
    lines.append("7. **Imputación**: `bathrooms`, `parking`, `age_years` → mediana por `property_type`; `price_usd`/`surface_m2` críticos → drop (50 filas)\n")
    lines.append("8. **Derivadas**: `price_per_m2 = price_usd/surface_m2`; `is_sold = sale_date.notna()`; `days_on_market` recalculado si faltaba\n")
    lines.append("\n---\n")
    lines.append("## 4. Validación post-limpieza\n")
    if CLEAN.exists():
        clean = pd.read_csv(CLEAN)
        lines.append(f"- **Clean shape:** {clean.shape} (raw 2557 → flag 2500 → clean 2349)\n")
        lines.append(f"- **Duplicados restantes:** exactos {clean.duplicated().sum()}, por property_id {clean.duplicated(subset=['property_id']).sum()}\n")
        lines.append(f"- **Nulls restantes:** {clean.isna().sum().to_dict()}\n")
        lines.append(f"- **Neighborhoods únicos:** {clean['neighborhood'].nunique()} → {sorted(clean['neighborhood'].unique())}\n")
        lines.append(f"- **Locations únicos:** {clean['location'].unique().tolist()}\n")
        lines.append(f"- **Rangos válidos:** price_usd {clean['price_usd'].min():,.0f}–{clean['price_usd'].max():,.0f} | surface_m2 {clean['surface_m2'].min():.1f}–{clean['surface_m2'].max():.1f} | price_per_m2 {clean['price_per_m2'].min():.0f}–{clean['price_per_m2'].max():.0f}\n")
        lines.append(f"- **Fechas:** pub {clean['publication_date'].min()} → {clean['publication_date'].max()} | ventas con fecha {clean['sale_date'].notna().sum()} / {len(clean)} ({clean['sale_date'].notna().mean()*100:.1f}% vendidas)\n")
    else:
        lines.append("- Clean aún no generado.\n")
    lines.append("\n---\n")
    lines.append("## 5. Limitaciones y trazabilidad\n")
    lines.append("- Los outliers se **remueven** del dataset analítico pero se conservan en `data/processed/properties_with_outlier_flag.csv` con columna `is_outlier` para auditoría.\n")
    lines.append("- La imputación por mediana conserva la distribución por tipo pero **reduce varianza**; no usar para modelado sin flag de imputado.\n")
    lines.append("- `price_per_m2` derivado asume precio/superficie independientes; no corrige por tipo de propiedad ni antigüedad (ver correlaciones).\n")
    lines.append("- 50 filas con `price_usd` o `surface_m2` nulos se descartan porque son **campos críticos** no imputables sin sesgo.\n")
    text = "".join(lines)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(text, encoding="utf-8")
    # safe print for cp1252
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii","replace").decode())
    print(f"\n[ok] Reporte guardado en {OUT_MD}")

if __name__ == "__main__":
    report()
