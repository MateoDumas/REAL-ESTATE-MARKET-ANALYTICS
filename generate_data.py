"""
Real Estate Market Analytics — Synthetic Data Generator
Buenos Aires — Datos SINTÉTICOS con problemas de calidad controlados
NO son datos reales. Generados para fines educativos / analíticos.
"""
import numpy as np
import pandas as pd
import random
from datetime import date, timedelta

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

N_PROPERTIES = 2500

# ── Neighborhoods (CABA + conurbano premium) con pricing tier ──
NEIGHBORHOODS = {
    "Palermo":        {"tier": "premium", "base_price_m2": 3200, "volatility": 0.18},
    "Recoleta":       {"tier": "premium", "base_price_m2": 3400, "volatility": 0.16},
    "Puerto Madero":  {"tier": "luxury",  "base_price_m2": 4200, "volatility": 0.22},
    "Belgrano":       {"tier": "premium", "base_price_m2": 2900, "volatility": 0.17},
    "Núñez":          {"tier": "mid-high","base_price_m2": 2600, "volatility": 0.15},
    "Caballito":      {"tier": "mid",     "base_price_m2": 2100, "volatility": 0.14},
    "Villa Urquiza":  {"tier": "mid",     "base_price_m2": 2000, "volatility": 0.14},
    "Almagro":        {"tier": "mid",     "base_price_m2": 1900, "volatility": 0.13},
    "Villa Crespo":   {"tier": "mid",     "base_price_m2": 1950, "volatility": 0.14},
    "San Telmo":      {"tier": "mid-high","base_price_m2": 2300, "volatility": 0.19},
    "Barracas":       {"tier": "mid-low", "base_price_m2": 1600, "volatility": 0.16},
    "La Boca":        {"tier": "low",     "base_price_m2": 1300, "volatility": 0.18},
    "Flores":         {"tier": "mid-low", "base_price_m2": 1500, "volatility": 0.13},
    "Mataderos":      {"tier": "low",     "base_price_m2": 1200, "volatility": 0.12},
    "Liniers":        {"tier": "low",     "base_price_m2": 1250, "volatility": 0.12},
    "Saavedra":       {"tier": "mid",     "base_price_m2": 1850, "volatility": 0.14},
    "Coghlan":        {"tier": "mid-high","base_price_m2": 2400, "volatility": 0.15},
    "Colegiales":     {"tier": "mid-high","base_price_m2": 2500, "volatility": 0.15},
    "Chacarita":      {"tier": "mid",     "base_price_m2": 2000, "volatility": 0.14},
    "Boedo":          {"tier": "mid-low", "base_price_m2": 1550, "volatility": 0.13},
}

PROPERTY_TYPES = ["Departamento", "Casa", "PH", "Loft", "Duplex"]
# surface ranges por tipo
SURFACE_CFG = {
    "Departamento": (28, 180),
    "Casa": (80, 450),
    "PH": (45, 220),
    "Loft": (30, 110),
    "Duplex": (55, 260),
}

AMENITIES_POOL = ["pileta","gimnasio","SUM","parrilla","balcon","terraza","cochera","seguridad 24h","laundry","jardin","quincho","cowork"]

# Location detail
LOCATIONS_CABA = list(NEIGHBORHOODS.keys())

def random_date(start: date, end: date):
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def weighted_neighborhood():
    # Más volumen en Palermo, Caballito, Belgrano
    weights = {
        "Palermo": 14, "Recoleta": 7, "Puerto Madero": 3, "Belgrano": 10,
        "Núñez": 6, "Caballito": 10, "Villa Urquiza": 6, "Almagro": 7,
        "Villa Crespo": 6, "San Telmo": 5, "Barracas": 4, "La Boca": 3,
        "Flores": 4, "Mataderos": 2, "Liniers": 2, "Saavedra": 4,
        "Coghlan": 3, "Colegiales": 3, "Chacarita": 3, "Boedo": 2,
    }
    pops = list(weights.keys())
    w = list(weights.values())
    return random.choices(pops, weights=w, k=1)[0]

def generate_clean_properties(n=N_PROPERTIES):
    rows = []
    pub_start = date(2022, 1, 1)
    pub_end = date(2024, 12, 31)
    for i in range(1, n+1):
        prop_id = f"PROP-{i:05d}"
        ptype = random.choices(PROPERTY_TYPES, weights=[55,15,12,8,10], k=1)[0]
        nbh = weighted_neighborhood()
        cfg = NEIGHBORHOODS[nbh]
        lo, hi = SURFACE_CFG[ptype]
        # surface lognormal-ish
        surface = float(np.clip(np.random.normal((lo+hi)/2, (hi-lo)/5), lo, hi).round(1))

        rooms = int(np.clip(round(surface/35 + np.random.normal(0,0.7)), 1, 6))
        bathrooms = int(np.clip(round(rooms/1.8 + np.random.normal(0,0.5)), 1, 4))
        parking = int(np.random.choice([0,1,2], p=[0.55,0.35,0.10]))
        age = int(np.clip(np.random.gamma(3, 8), 0, 80).round())

        # price: base_price_m2 * surface con ajustes
        base = cfg["base_price_m2"]
        # age discount: 0.6% per year capped 30%
        age_factor = max(0.70, 1 - age*0.006)
        # rooms/bath premium slight
        type_premium = {"Departamento":1.0, "Casa":1.12, "PH":1.05, "Loft":1.08, "Duplex":1.06}[ptype]
        parking_premium = 1 + parking*0.04
        # noise
        noise = np.random.normal(1, cfg["volatility"])
        price_m2 = base * age_factor * type_premium * parking_premium * noise
        price_m2 = max(600, price_m2)
        price = float(round(price_m2 * surface / 1000) * 1000)  # round to 1000
        # amenidades
        k_amen = np.random.choice([0,1,2,3,4], p=[0.15,0.25,0.30,0.20,0.10])
        amenities = ", ".join(random.sample(AMENITIES_POOL, k=k_amen)) if k_amen>0 else ""

        pub_date = random_date(pub_start, pub_end)
        # sale date 60% sold, days on market 15-360
        sold = random.random() < 0.60
        if sold:
            dom = int(np.clip(np.random.gamma(4, 22), 7, 500))
            sale_date = pub_date + timedelta(days=dom)
            if sale_date > date(2025, 6, 30):
                sale_date = date(2025, 6, 30)
                dom = (sale_date - pub_date).days
        else:
            sale_date = None
            dom = None

        rows.append({
            "property_id": prop_id,
            "property_type": ptype,
            "location": "CABA",
            "neighborhood": nbh,
            "price_usd": price,
            "surface_m2": surface,
            "rooms": rooms,
            "bathrooms": bathrooms,
            "parking": parking,
            "age_years": age,
            "amenities": amenities,
            "publication_date": pub_date.isoformat(),
            "sale_date": sale_date.isoformat() if sale_date else "",
            "days_on_market": dom,
        })
    df = pd.DataFrame(rows)
    return df

def inject_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # allow mixed types for format injection
    df["price_usd"] = df["price_usd"].astype(object)
    df["surface_m2"] = df["surface_m2"].astype(object)
    n = len(df)

    # 1) NULLs ~5-7% en columnas seleccionadas
    for col, frac in [("bathrooms",0.04), ("parking",0.03), ("age_years",0.05), ("amenities",0.06), ("sale_date",0.0), ("price_usd",0.01), ("surface_m2",0.01)]:
        idx = np.random.choice(n, size=int(n*frac), replace=False)
        df.loc[idx, col] = np.nan if col not in ["amenities","sale_date"] else np.nan
        # for numeric, set NaN; for amenities set NaN

    # 2) Duplicates: 1.5% duplicados exactos + 0.8% duplicados por property_id distinto pero mismos datos
    dup_idx = np.random.choice(n, size=int(n*0.015), replace=False)
    dups = df.iloc[dup_idx].copy()
    df = pd.concat([df, dups], ignore_index=True)

    # near-duplicates: same property_id duplicated with slight variation -> we keep same property_id
    dup2_idx = np.random.choice(n, size=int(n*0.008), replace=False)
    dups2 = df.iloc[dup2_idx].copy()
    # tiny price variation
    dups2["price_usd"] = dups2["price_usd"] * np.random.uniform(0.97, 1.03, len(dups2))
    df = pd.concat([df, dups2], ignore_index=True)

    # 3) Incorrect formats
    # 3a) price as string with "$" y "," en 3%
    fmt_idx = np.random.choice(len(df), size=int(len(df)*0.03), replace=False)
    def fmt_price(x):
        if pd.isna(x): return x
        return f"$ {x:,.0f}".replace(",", ".")  # e.g. $ 125.000
    df.loc[fmt_idx, "price_usd"] = df.loc[fmt_idx, "price_usd"].apply(fmt_price)

    # 3b) surface with "m2" suffix en 2%
    fmt2_idx = np.random.choice(len(df), size=int(len(df)*0.02), replace=False)
    df.loc[fmt2_idx, "surface_m2"] = df.loc[fmt2_idx, "surface_m2"].apply(lambda x: f"{x} m2" if pd.notna(x) else x)

    # 3c) dates with mixed formats DD/MM/YYYY en 4%
    date_idx = np.random.choice(len(df), size=int(len(df)*0.04), replace=False)
    for i in date_idx:
        for col in ["publication_date","sale_date"]:
            v = df.at[i, col]
            if pd.notna(v) and v != "":
                try:
                    d = pd.to_datetime(v)
                    df.at[i, col] = d.strftime("%d/%m/%Y")
                except: pass

    # 3d) neighborhood inconsistent names en 5%
    inconsist_map = {
        "Palermo": ["palermo","PALERMO","Palermo ","Palermo Soho","Palermo Hollywood"],
        "Recoleta": ["recoleta","RECOLETA","Recoleta "],
        "Puerto Madero": ["Pto. Madero","Puerto madero","PUERTO MADERO"],
        "Villa Urquiza": ["V. Urquiza","Villa Urquiza ","villa urquiza"],
        "Villa Crespo": ["V. Crespo","Villa crespo"],
        "San Telmo": ["San telmo","SAN TELMO"],
    }
    inc_idx = np.random.choice(len(df), size=int(len(df)*0.05), replace=False)
    for i in inc_idx:
        nbh = df.at[i, "neighborhood"]
        if nbh in inconsist_map:
            df.at[i, "neighborhood"] = random.choice(inconsist_map[nbh])

    # 4) Outliers: precios absurdos y superficies absurdas
    out_n = int(len(df)*0.012)
    out_idx = np.random.choice(len(df), size=out_n, replace=False)
    for i in out_idx:
        if random.random() < 0.5:
            # price outlier x4-6
            try:
                v = df.at[i, "price_usd"]
                if isinstance(v, str):
                    # parse roughly
                    num = float(v.replace("$","").replace(".","").replace(",",".").strip())
                    df.at[i,"price_usd"] = num * random.uniform(4,6)
                elif pd.notna(v):
                    df.at[i,"price_usd"] = v * random.uniform(4,6)
            except: pass
        else:
            try:
                v = df.at[i,"surface_m2"]
                if isinstance(v, str):
                    num = float(v.replace("m2","").strip())
                    df.at[i,"surface_m2"] = num * random.uniform(3,5)
                elif pd.notna(v):
                    df.at[i,"surface_m2"] = v * random.uniform(3,5)
            except: pass

    # 5) Algunos registros con location inconsistente (Guranteed CABA pero ponemos "Capital Federal" etc)
    loc_idx = np.random.choice(len(df), size=int(len(df)*0.03), replace=False)
    for i in loc_idx:
        df.at[i,"location"] = random.choice(["Capital Federal","CABA ","caba","Bs As"])

    # 6) Amenities con separadores inconsistentes
    amen_idx = np.random.choice(len(df), size=int(len(df)*0.04), replace=False)
    for i in amen_idx:
        v = df.at[i,"amenities"]
        if pd.notna(v) and v!="":
            df.at[i,"amenities"] = v.replace(", ", ";").replace(",", " ; ")

    df = df.sample(frac=1, random_state=RANDOM_SEED).reset_index(drop=True)
    return df

def build_locations_table():
    rows=[]
    for nbh, cfg in NEIGHBORHOODS.items():
        rows.append({
            "neighborhood": nbh,
            "location": "CABA",
            "zone": cfg["tier"],
            "base_price_m2_usd": cfg["base_price_m2"],
            "avg_volatility": cfg["volatility"],
        })
    return pd.DataFrame(rows)

def build_transactions_table(props_df):
    # derive from props where sale_date not null/empty
    df = props_df.copy()
    # parse sale_date existence
    mask = df["sale_date"].notna() & (df["sale_date"].astype(str).str.strip() != "")
    sold = df[mask].copy()
    # generate transaction fields
    sold["transaction_id"] = ["TXN-"+f"{i:05d}" for i in range(1, len(sold)+1)]
    sold["sale_price_usd"] = sold["price_usd"]  # for synthesis sale=listing
    # add small negotiation discount 0-8%
    def apply_discount(x):
        if isinstance(x, str):
            try:
                num = float(x.replace("$","").replace(".","").replace(",",".").strip())
            except: return x
            return num * random.uniform(0.92, 1.0)
        elif pd.notna(x):
            return x * random.uniform(0.92, 1.0)
        return x
    sold["sale_price_usd"] = sold["sale_price_usd"].apply(apply_discount)
    # reorder cols
    cols = ["transaction_id","property_id","neighborhood","property_type","sale_price_usd","surface_m2","publication_date","sale_date","days_on_market"]
    sold = sold[cols]
    return sold

if __name__ == "__main__":
    import pathlib
    out_data = pathlib.Path("data")
    out_raw = out_data / "raw"
    out_raw.mkdir(parents=True, exist_ok=True)

    clean = generate_clean_properties(N_PROPERTIES)
    dirty = inject_quality_issues(clean)

    locations = build_locations_table()
    transactions = build_transactions_table(dirty)

    # save
    dirty.to_csv(out_raw / "properties.csv", index=False, encoding="utf-8")
    locations.to_csv(out_raw / "locations.csv", index=False, encoding="utf-8")
    transactions.to_csv(out_raw / "transactions.csv", index=False, encoding="utf-8")

    # also save clean for reference (not shipped as main, but for QA)
    clean.to_csv(out_data / "properties_clean_reference.csv", index=False, encoding="utf-8")

    print(f"Generated: {len(dirty)} properties (incl. duplicates/outliers)")
    print(f"Locations: {len(locations)}")
    print(f"Transactions: {len(transactions)}")
    print("Done. Files in data/raw/")
