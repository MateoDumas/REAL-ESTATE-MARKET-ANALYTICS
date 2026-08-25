"""
src/data_cleaning.py
Limpieza de datos sintéticos — documenta cada problema controlado.
Consume data/raw/properties.csv y produce data/processed/properties_clean.csv
"""
import re
import pandas as pd
import numpy as np

RAW = "data/raw/properties.csv"
CLEAN = "data/processed/properties_clean.csv"

# Mapa de normalización de barrios (incluye variantes introducidas)
NEIGHBORHOOD_MAP = {
    "palermo": "Palermo", "PALERMO": "Palermo", "Palermo ": "Palermo",
    "Palermo Soho": "Palermo", "Palermo Hollywood": "Palermo",
    "recoleta": "Recoleta", "RECOLETA": "Recoleta", "Recoleta ": "Recoleta",
    "Pto. Madero": "Puerto Madero", "Puerto madero": "Puerto Madero", "PUERTO MADERO": "Puerto Madero",
    "V. Urquiza": "Villa Urquiza", "Villa Urquiza ": "Villa Urquiza", "villa urquiza": "Villa Urquiza",
    "V. Crespo": "Villa Crespo", "Villa crespo": "Villa Crespo",
    "San telmo": "San Telmo", "SAN TELMO": "San Telmo",
    # también normaliza stripping general
}
# Lista canónica (20 barrios)
CANONICAL = ["Palermo","Recoleta","Puerto Madero","Belgrano","Núñez","Caballito","Villa Urquiza","Almagro","Villa Crespo","San Telmo","Barracas","La Boca","Flores","Mataderos","Liniers","Saavedra","Coghlan","Colegiales","Chacarita","Boedo"]

LOCATION_MAP = {"Capital Federal":"CABA","CABA ":"CABA","caba":"CABA","Bs As":"CABA"}

def parse_price(v):
    if pd.isna(v) or str(v).strip()=="":
        return np.nan
    s_orig = str(v).strip()
    s = s_orig
    # If it was formatted as Argentine currency with "$" and "." thousands sep
    if "$" in s_orig:
        s = s.replace("$","").strip()
        s = s.replace(".","").replace(",","").strip()
        try:
            return float(s)
        except:
            return np.nan
    # Otherwise it's a plain numeric string like "105000.0" — parse directly
    s = s.replace(",","").strip()
    try:
        return float(s)
    except:
        # fallback: remove dots as thousands
        try:
            return float(s.replace(".",""))
        except:
            return np.nan

def parse_surface(v):
    if pd.isna(v) or str(v).strip()=="":
        return np.nan
    s = str(v).strip().lower().replace("m2","").replace("m²","").strip()
    s = s.replace(",",".")
    try:
        return float(s)
    except:
        return np.nan

def clean_amenities(v):
    if pd.isna(v) or str(v).strip()=="":
        return ""
    s = str(v)
    # unify separators ; -> , and strip spaces
    s = s.replace(";", ",").replace("  "," ")
    # split and dedup
    parts = [p.strip().lower() for p in s.split(",") if p.strip()!=""]
    # title case for display
    parts = sorted(set(parts))
    return ", ".join(parts)

def normalize_neighborhood(v):
    if pd.isna(v):
        return np.nan
    s = str(v).strip()
    if s in NEIGHBORHOOD_MAP:
        return NEIGHBORHOOD_MAP[s]
    # fallback: strip and title-like, check case-insensitive
    s_stripped = s.strip()
    for canon in CANONICAL:
        if s_stripped.lower() == canon.lower():
            return canon
    # also handle trailing spaces variations
    s_clean = s.strip()
    if s_clean in CANONICAL:
        return s_clean
    return s_clean  # unknown but cleaned

def main():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False, encoding="utf-8")
    # Replace empty strings with NaN for numeric handling
    df.replace("", np.nan, inplace=True)
    print(f"[raw] shape: {df.shape}")
    print(df.head(3).to_string())

    initial_rows = len(df)

    # --- 1) Parse price & surface that may be strings ---
    df["price_usd"] = df["price_usd"].apply(parse_price)
    df["surface_m2"] = df["surface_m2"].apply(parse_surface)

    # --- 2) Normalize neighborhood & location ---
    df["neighborhood"] = df["neighborhood"].apply(normalize_neighborhood)
    df["location"] = df["location"].apply(lambda x: LOCATION_MAP.get(str(x).strip(), str(x).strip()) if pd.notna(x) else x)
    df["neighborhood"] = df["neighborhood"].str.strip()
    df["location"] = df["location"].str.strip()

    # --- 3) Parse dates (mixed formats ISO + DD/MM/YYYY) ---
    def _parse_mixed(s):
        if pd.isna(s) or str(s).strip()=="":
            return pd.NaT
        txt = str(s).strip()
        # Try ISO first
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return pd.to_datetime(txt, format=fmt)
            except:
                continue
        # fallback flexible
        return pd.to_datetime(txt, errors="coerce", dayfirst=True)
    for col in ["publication_date","sale_date"]:
        df[col] = df[col].apply(_parse_mixed)

    # --- 4) Numeric types ---
    for col in ["rooms","bathrooms","parking","age_years","days_on_market"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["price_usd"] = pd.to_numeric(df["price_usd"], errors="coerce")
    df["surface_m2"] = pd.to_numeric(df["surface_m2"], errors="coerce")

    # --- 5) Clean amenities ---
    df["amenities"] = df["amenities"].apply(clean_amenities)

    # --- 6) Recalculate days_on_market where possible (if missing but dates exist) ---
    mask_recalc = df["days_on_market"].isna() & df["publication_date"].notna() & df["sale_date"].notna()
    df.loc[mask_recalc, "days_on_market"] = (df.loc[mask_recalc, "sale_date"] - df.loc[mask_recalc, "publication_date"]).dt.days

    # --- 7) Remove exact duplicates (all columns) ---
    before_dup = len(df)
    df = df.drop_duplicates(keep="first")
    print(f"Exact duplicates removed: {before_dup - len(df)}")

    # --- 8) Remove duplicate property_id keeping first (near-duplicates) ---
    before_pid = len(df)
    df = df.sort_values("publication_date").drop_duplicates(subset=["property_id"], keep="first")
    print(f"property_id duplicates removed: {before_pid - len(df)}")

    # --- 9) Outlier treatment (IQR + hard caps) ---
    # Combinamos IQR extremo (3*IQR) + hard caps para capturar outliers sintéticos (1.2% inyectados)
    df["_ppm2_tmp"] = df["price_usd"] / df["surface_m2"]
    masks = {}
    for col in ["price_usd","surface_m2","_ppm2_tmp"]:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        m = (df[col] < q1 - 3*iqr) | (df[col] > q3 + 3*iqr)
        masks[col] = m
        print(f"  {col} IQR 3* outlier count: {m.sum()} (thr low {q1-3*iqr:.1f} high {q3+3*iqr:.1f})")
    # Hard caps adicionales (errores de carga)
    hard_mask = (df["price_usd"] > 1_500_000) | (df["surface_m2"] > 500) | (df["price_usd"] < 20_000) | (df["surface_m2"] < 15)
    outlier_mask = masks["price_usd"] | masks["surface_m2"] | masks["_ppm2_tmp"] | hard_mask
    print(f"Extreme outliers flagged (union IQR+hard): {outlier_mask.sum()} ({outlier_mask.mean()*100:.2f}%)")
    df["is_outlier"] = outlier_mask
    df_clean_no_extreme = df[~outlier_mask].copy()
    print(f"After removing extreme outliers: {len(df_clean_no_extreme)} rows (removed {outlier_mask.sum()})")
    df.drop(columns=["_ppm2_tmp"], inplace=True)
    df_clean_no_extreme.drop(columns=["_ppm2_tmp"], inplace=True, errors="ignore")

    # For imputation: only impute where reasonable
    # bathrooms, parking, age_years median imputation per property_type
    df_target = df_clean_no_extreme.copy()
    for col in ["bathrooms","parking","age_years"]:
        df_target[col] = df_target.groupby("property_type")[col].transform(lambda s: s.fillna(s.median()))
        df_target[col] = df_target[col].fillna(df_target[col].median())
    # surface_m2 and price_usd: drop rows where still NaN (critical fields)
    before_drop = len(df_target)
    df_target = df_target.dropna(subset=["price_usd","surface_m2"])
    print(f"Dropped rows with critical NaN price/surface: {before_drop - len(df_target)}")

    # Derived
    df_target["price_per_m2"] = (df_target["price_usd"] / df_target["surface_m2"]).round(2)
    df_target["property_id"] = df_target["property_id"].astype(str)
    df_target["is_sold"] = df_target["sale_date"].notna()

    # Sort
    df_target = df_target.sort_values("publication_date").reset_index(drop=True)

    # Save full cleaned (without extreme) and also save with outlier flag
    # Full with flag for audit
    df.to_csv("data/processed/properties_with_outlier_flag.csv", index=False, encoding="utf-8")
    df_target.to_csv(CLEAN, index=False, encoding="utf-8")
    print(f"[clean] shape: {df_target.shape} -> {CLEAN}")
    print(df_target.dtypes.to_string())
    print(df_target["neighborhood"].value_counts().head(10).to_string())
    return df_target

if __name__ == "__main__":
    main()
